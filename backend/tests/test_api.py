from pathlib import Path


VALID_PAYLOAD = {
    "templateId": "selfie_basic",
    "deviceInfo": {
        "brand": "Xiaomi",
        "model": "23127PN0CC",
        "sdkInt": 34,
    },
    "cameraParams": {
        "exposureCompensation": 0,
        "awbMode": "AUTO",
        "afMode": "CONTINUOUS_PICTURE",
        "zoomRatio": 1.0,
    },
    "poseSummary": {
        "subjectCount": 1,
        "centerOffsetX": 0.02,
        "centerOffsetY": 0.01,
        "bodyScale": 0.6,
        "headPitch": 0.0,
        "headYaw": 0.0,
    },
    "historyContext": {
        "recentScores": [0.71, 0.74],
        "recentParamChanges": ["exposure:+1"],
    },
    "frameImageBase64": "aGVsbG8=",
}


async def test_healthz(client):
    response = await client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_list_templates(client):
    response = await client.get("/templates")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 4
    assert payload[0]["id"] == "selfie_basic"


async def test_score_frame_success(client, test_data_dir: Path):
    response = await client.post("/score-frame", json=VALID_PAYLOAD)
    assert response.status_code == 200
    payload = response.json()
    assert "score" in payload
    assert payload["reasonTags"]
    assert "thresholdReached" in payload

    logs = list((test_data_dir / "logs").glob("*.json"))
    assert logs


async def test_score_frame_invalid_template(client):
    payload = VALID_PAYLOAD | {"templateId": "unknown_template"}
    response = await client.post("/score-frame", json=payload)
    assert response.status_code == 404


async def test_score_frame_invalid_base64(client):
    payload = VALID_PAYLOAD | {"frameImageBase64": "%%%"}
    response = await client.post("/score-frame", json=payload)
    assert response.status_code == 422


async def test_score_frame_upstream_failure_returns_503(failing_client, test_data_dir: Path):
    response = await failing_client.post("/score-frame", json=VALID_PAYLOAD)
    assert response.status_code == 503

    logs = list((test_data_dir / "logs").glob("*.json"))
    assert logs
