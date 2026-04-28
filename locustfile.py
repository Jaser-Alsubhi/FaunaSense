from io import BytesIO

from locust import HttpUser, between, task


def build_fake_image_bytes() -> bytes:
    # Minimal fake binary payload.
    return b"fake-image-content"


class FaunaSenseUser(HttpUser):
    wait_time = between(1, 3)

    @task(4)
    def open_root(self) -> None:
        self.client.get("/", name="GET /")

    @task(3)
    def health_check(self) -> None:
        self.client.get("/health", name="GET /health")

    @task(5)
    def upload_report_valid(self) -> None:
        files = {
            "file": ("test.jpg", BytesIO(build_fake_image_bytes()), "image/jpeg")
        }
        data = {
            "latitude": "54.9783",
            "longitude": "-1.6178",
            "notes": "Locust test wildlife report"
        }
        self.client.post(
            "/reports/upload",
            files=files,
            data=data,
            name="POST /reports/upload (valid)"
        )

    @task(2)
    def upload_report_invalid(self) -> None:
        # Deliberately incomplete request to trigger validation errors if your endpoint enforces required fields.
        data = {
            "latitude": "54.9783"
        }
        self.client.post(
            "/reports/upload",
            data=data,
            name="POST /reports/upload (invalid)"
        )


class FaunaSenseFailureUser(HttpUser):
    wait_time = between(5, 10)

    @task
    def trigger_server_error(self) -> None:
        self.client.get("/sentry-debug", name="GET /sentry-debug")