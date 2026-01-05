import re
import random
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from faker import Faker

fake = Faker('pt_BR')


def generate_mock_receipt() -> Dict[str, Any]:
    """
    Generates a random mock receipt for testing purposes.
    Returns a dictionary suitable for populating the UI.
    """
    # 90% chance of valid plate
    if random.random() < 0.9:
        # Generate valid Mercosul or Old
        if random.random() < 0.5:
            # ABC1D23
            plate = f"{fake.random_uppercase_letter()}{fake.random_uppercase_letter()}{fake.random_uppercase_letter()}{random.randint(0, 9)}{fake.random_uppercase_letter()}{random.randint(0, 9)}{random.randint(0, 9)}"
        else:
            # ABC-1234
            plate = f"{fake.random_uppercase_letter()}{fake.random_uppercase_letter()}{fake.random_uppercase_letter()}-{random.randint(1000, 9999)}"
    else:
        plate = "INVALIDO"
    current_km = random.randint(10000, 200000)
    # 95% chance of valid KM (previous <= current)
    if random.random() < 0.95:
        previous_km = current_km - random.randint(100, 1000)
        if previous_km < 0: previous_km = 0
    else:
        previous_km = current_km + 100  # Error case

    val_total = round(random.uniform(50.0, 500.0), 2)
    # Generate 1-3 tax items
    taxes = [round(val_total * random.uniform(0.05, 0.15), 2) for _ in range(random.randint(1, 3))]
    taxes_str = ", ".join(map(str, taxes))

    return {
        "numero_nota": str(random.randint(100000, 999999)),
        "chave_acesso": "".join([str(random.randint(0, 9)) for _ in range(44)]),
        "data_hora": fake.date_time_this_year(),
        "cnpj": fake.cnpj(),
        "nome_fantasia": fake.company(),
        "cidade_uf": f"{fake.city()}/{fake.state_abbr()}",
        "placa": plate,
        "motorista": fake.name(),
        "km_atual": current_km,
        "km_anterior": previous_km,
        "valor_total": val_total,
        "impostos_input": taxes_str,
        "tipo_combustivel": random.choice(["Gasolina", "Etanol", "Diesel"]),
        "endereco_posto": f"{fake.street_address()}, {fake.city()}-{fake.state_abbr()}"
    }


def get_demo_receipt_data(plate_input: str = "") -> Dict[str, Any]:
    """
    Returns specific demo data based on the provided license plate.
    Simulates intelligent OCR extraction for different scenarios.
    """
    clean_plate = plate_input.replace("-", "").upper().strip()

    # Scenario 2: Fiat Uno (New Upload)
    if clean_plate == "FYM9C78":
        return {
            "numero_nota": "000432890",
            "chave_acesso": "31260123674978000134650010004328901006636828",
            "data_hora": datetime(2026, 1, 5, 8, 23, 14),
            "cnpj": "23.674.978/0001-34",
            "nome_fantasia": "NOVA ALIANCA EIRELI",
            "cidade_uf": "TRES CORACOES/MG",
            "endereco_posto": "AV HAROLDO REZENDE, 413, SANTA TEREZA",
            "placa": "FYM9C78",
            "motorista": "PATRICK",  # Extracted from receipt, even if user typed Glauber
            "km_atual": 172575,
            "km_anterior": 172100,
            "valor_total": 156.29,
            "impostos_input": "10.94, 18.13",
            "tipo_combustivel": "Etanol"
        }

    # Scenario 1: Default/Old (QUL6C66)
    return {
        "numero_nota": "000432891",
        "chave_acesso": "31260123674978000134650010004328911100663686",
        "data_hora": datetime(2026, 1, 5, 8, 30, 39),
        "cnpj": "23.674.978/0001-34",
        "nome_fantasia": "NOVA ALIANCA EIRELI",
        "cidade_uf": "TRES CORACOES/MG",
        "endereco_posto": "AV HAROLDO REZENDE, 413, SANTA TEREZA",
        "placa": "QUL6C66",
        "motorista": "VINICIUS",
        "km_atual": 114900,
        "km_anterior": 114750,
        "valor_total": 164.78,
        "impostos_input": "11.53, 19.11",
        "tipo_combustivel": "Etanol"
    }


def generate_mock_history(n_rows: int = 50) -> list[Dict[str, Any]]:
    """
    Generates a list of historical transaction data for the dashboard.
    """
    history = []
    # Create 5 fixed vehicles for consistent charts
    fleet = [
        f"{fake.random_uppercase_letter()}{fake.random_uppercase_letter()}{fake.random_uppercase_letter()}{random.randint(0, 9)}{fake.random_uppercase_letter()}{random.randint(0, 9)}{random.randint(0, 9)}"
        for _ in range(5)]

    for _ in range(n_rows):
        total = round(random.uniform(100, 800), 2)
        fuel_type = random.choice(["Gasolina", "Diesel", "Etanol"])
        price = 5.50 if fuel_type == "Gasolina" else (4.50 if fuel_type == "Diesel" else 3.80)
        liters = round(total / price, 2)

        # Simulate efficiency (8-12 km/l for Gas, 9-13 for Diesel, 6-9 for Etanol)
        efficiency = random.uniform(8, 12) if fuel_type == "Gasolina" else (
            random.uniform(9, 13) if fuel_type == "Diesel" else random.uniform(6, 9))
        km_driven = round(liters * efficiency, 0)

        history.append({
            "data": fake.date_time_between(start_date='-30d', end_date='now'),
            "placa": random.choice(fleet),
            "valor_total": total,
            "litros": liters,
            "km_percorrido": km_driven,
            "combustivel": fuel_type,
            "fornecedor": fake.company()
        })
    return sorted(history, key=lambda x: x["data"])


def validate_license_plate(plate: str) -> str:
    """
    Validates and formats license plates.
    Supports Mercosul (ABC1D23) and Old format (ABC-1234).
    Returns 'placa_invalida' if format does not match.
    """
    # Remove hyphens and uppercase
    clean_plate = plate.replace("-", "").upper()
    # Mercosul pattern: 3 letters, 1 number, 1 letter, 2 numbers (e.g., ABC1D23)
    mercosul_pattern = r'^[A-Z]{3}[0-9][A-Z][0-9]{2}$'

    # Old pattern: 3 letters, 4 numbers (e.g., ABC1234)
    old_pattern = r'^[A-Z]{3}[0-9]{4}$'
    if re.match(mercosul_pattern, clean_plate):
        return clean_plate

    if re.match(old_pattern, clean_plate):
        # Return as ABC-1234 for old format standardization?
        # User requested: "Formate como Mercosul (ABC1D23) ou Antigo (ABC-1234)"
        return f"{clean_plate[:3]}-{clean_plate[3:]}"
    return "placa_invalida"


def validate_km(current_km: float, previous_km: float) -> bool:
    """
    Validates if current KM is logically consistent (>= previous KM).
    """
    return current_km >= previous_km


def calculate_taxes(taxes_found: list[float]) -> float:
    """
    Sums all found tax values.
    """
    return round(sum(taxes_found), 2)


def generate_fleet_json(
        data_hora: str,
        numero_nota: str,
        chave_acesso: str,
        cnpj_fornecedor: str,
        nome_fantasia: str,
        cidade_uf: str,
        valor_total: float,
        taxes_found: list[float],
        tipo_combustivel: str,
        placa: str,
        motorista: str,
        km_atual: float,
        km_anterior: float = 0
) -> Dict[str, Any]:
    """
    Generates the strict JSON structure required by FleetAI.
    """

    formatted_plate = validate_license_plate(placa)
    total_impostos = calculate_taxes(taxes_found)
    km_consistente = validate_km(km_atual, km_anterior)

    alerta = None
    if formatted_plate == "placa_invalida":
        alerta = "Placa com formato inválido."
    elif not km_consistente:
        alerta = f"Inconsistência de KM: Atual ({km_atual}) é menor que Anterior ({km_anterior})."
    return {
        "transacao": {
            "data_hora": data_hora,
            "numero_nota": numero_nota,
            "chave_acesso": chave_acesso
        },
        "fornecedor": {
            "cnpj": cnpj_fornecedor,
            "nome_fantasia": nome_fantasia,
            "cidade_uf": cidade_uf
        },
        "valores": {
            "valor_total": valor_total,
            "total_impostos": total_impostos,
            "tipo_combustivel": tipo_combustivel
        },
        "frota": {
            "placa": formatted_plate,
            "motorista": motorista,
            "km_atual": km_atual
        },
        "status_validacao": {
            "km_consistente": km_consistente,
            "alerta": alerta
        }
    }


