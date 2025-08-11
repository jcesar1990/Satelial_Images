# paleta_ndvi.py

# Paleta personalizada para NDVI y NDWI en formato [intervalos], [colores HEX]
paleta_satelite = {
    'valores': [
        -1.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
        0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.0
    ],
    'colores_ndvi': [
        "#FAFAFA",  # Muy bajo / sin vegetación
        "#FF7F7F",  # Muy pobre vegetación
        "#FF3300",  # Poca vegetación
        "#FF5100",  # Vegetación débil
        "#FF5E00",  # Vegetación baja
        "#FF8800",  # Vegetación moderada-baja
        "#FFA200",  # Vegetación moderada
        "#FFE00A",  # Vegetación moderada-alta
        "#FFEB52",  # Vegetación alta
        "#FFF200",  # Vegetación muy alta
        "#F2FA00",  # Vegetación muy densa
        "#D8F000",  # Vegetación muy densa
        "#C1E800",  # Vegetación muy densa
        "#AADE00",  # Vegetación muy densa
        "#94D400",  # Vegetación muy densa
        "#7ECC00",  # Vegetación muy densa
        "#61A100",  # Vegetación muy densa
        "#4A8000",  # Vegetación muy densa
        "#2C5500",  # Vegetación muy densa
        "#143200"   # Vegetación muy densa
    ],
    'colores_ndwi': [
        "#7f3b08",  # Marrón oscuro - suelo muy seco
        "#9c4b06",  # Marrón medio
        "#b35806",  # Marrón claro
        "#c46a05",  # Marrón amarillento
        "#d67b04",  # Marrón más claro
        "#f1a340",  # Amarillo-marrón
        "#f7bb6b",  # Amarillo claro
        "#fee0b6",  # Beige
        "#f7f7f7",  # Gris claro - transiciones secas
        "#d1e5f0",  # Azul muy claro
        "#92c5de",  # Azul claro
        "#6aa1d7",  # Azul cielo
        "#4393c3",  # Azul intermedio
        "#2a7db1",  # Azul fuerte
        "#2166ac",  # Azul fuerte más oscuro
        "#1a4f91",  # Azul más intenso
        "#08306b",  # Azul muy oscuro - agua profunda
        "#081d58",  # Azul marino profundo
        "#041234",  # Casi negro azulado
        "#000000"   # Negro
    ]
}

