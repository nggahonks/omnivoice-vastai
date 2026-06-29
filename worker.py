#!/usr/bin/env python3
# =========================================================
# OmniVoice PyWorker untuk Vast.ai Serverless
# File ini di-clone dari GitHub dan dijalankan oleh Vast.ai
# =========================================================

from vastai import (
    Worker,
    WorkerConfig,
    HandlerConfig,
    BenchmarkConfig,
    LogActionConfig,
)

# =========================================================
# CONFIG
# =========================================================

MODEL_SERVER_URL  = "http://127.0.0.1"
MODEL_SERVER_PORT = 18000
MODEL_LOG_FILE    = "/var/log/omnivoice/server.log"

# =========================================================
# BENCHMARK PAYLOAD
# Payload contoh untuk benchmark setelah model loaded
# =========================================================

def tts_benchmark_generator():
    return {
        "action": "tts",
        "items": [
            {
                "id": "benchmark_001",
                "text": "Ini adalah teks benchmark untuk mengukur performa server."
            }
        ]
    }

# =========================================================
# WORKER CONFIG
# =========================================================

worker_config = WorkerConfig(
    model_server_url  = MODEL_SERVER_URL,
    model_server_port = MODEL_SERVER_PORT,
    model_log_file    = MODEL_LOG_FILE,

    handlers=[
        HandlerConfig(
            route="/tts",

            # OmniVoice tidak support parallel per item
            # tapi kita handle batch di server.py
            allow_parallel_requests=False,

            # Timeout 5 menit per request (batch bisa lama)
            max_queue_time=300.0,

            # Workload = jumlah item dalam batch
            workload_calculator=lambda payload: float(
                len(payload.get("items", [])) or 1
            ),

            benchmark_config=BenchmarkConfig(
                generator=tts_benchmark_generator,
                runs=2,
                concurrency=1,
            ),
        ),

        # Health check endpoint
        HandlerConfig(
            route="/health",
            allow_parallel_requests=True,
            max_queue_time=10.0,
            workload_calculator=lambda payload: 1.0,
        ),
    ],

    log_action_config=LogActionConfig(
        on_load=[
            "Model loaded!",
        ],
        on_error=[
            "ERROR",
            "Traceback (most recent call last):",
            "Exception:",
        ],
        on_info=[
            "Loading OmniVoice model",
        ],
    ),
)

# =========================================================
# RUN
# =========================================================

Worker(worker_config).run()
