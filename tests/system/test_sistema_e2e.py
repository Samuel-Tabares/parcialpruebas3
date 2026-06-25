import httpx


API_BASE_URL = "http://localhost:8001"


def test_flujo_completo_reserva_y_resumen_financiero():
    evento_id = "sistema-evento-xyz"

    reserva_response = httpx.post(
        f"{API_BASE_URL}/reservas/{evento_id}",
        json={
            "cliente_email": "sistema@correo.com",
            "zona": "General",
            "cantidad": 3,
        },
        timeout=10.0,
    )

    assert reserva_response.status_code == 201

    resumen_response = httpx.get(
        f"{API_BASE_URL}/reservas/{evento_id}/resumen",
        timeout=10.0,
    )

    assert resumen_response.status_code == 200
    assert resumen_response.json()["total_recaudado"] == 150000
