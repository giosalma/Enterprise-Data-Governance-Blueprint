"""
Pipeline de Calidad de Datos y Master Data Management (MDM) - PoC $0 USD
Autor: Said Giovanny Salazar Marín (DAMA-CDMP® | TOGAF®)
Estándares: DAMA-DMBOK2 (6 Dimensiones de Calidad y MDM), Zero Trust PII, Medallion (Bronze -> Silver -> Gold)

Ejecución:
    python src/run_mdm_pipeline.py
"""

import hashlib
import os
import re
import unicodedata
from datetime import datetime, date
from difflib import SequenceMatcher
import pandas as pd

# ==============================================================================
# CONFIGURACIÓN DE RUTAS Y REGLAS DE GOBIERNO (DGO)
# ==============================================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

TRUST_SCORES = {
    "CORE_TRANSACCIONAL": 95,
    "CRM_COMERCIAL": 85,
    "SISTEMA_LEGADO": 50,
}

VALID_DOC_TYPES = {"CC", "NIT", "CE", "PAS"}
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
DOC_PATTERNS = {
    "CC": re.compile(r"^\d{6,10}$"),
    "NIT": re.compile(r"^\d{9}(-\d)?$"),
    "CE": re.compile(r"^\d{5,10}$"),
    "PAS": re.compile(r"^[A-Za-z0-9]{6,12}$"),
}

# Regla de Oportunidad (Timeliness): ventana máxima sin actualización (2 años)
MAX_STALE_DAYS = 730

# Umbrales de emparejamiento probabilístico
THRESHOLD_AUTO_MERGE = 0.92
THRESHOLD_GRAY_ZONE = 0.80


def normalize_text(value: str) -> str:
    """Elimina tildes, signos y espacios redundantes para comparación MDM."""
    if pd.isna(value):
        return ""
    text = str(value).strip().upper()
    text = unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("utf-8")
    text = re.sub(r"[^A-Z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def similarity_score(a: str, b: str) -> float:
    """Similitud léxica normalizada entre dos cadenas (0.0 a 1.0)."""
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()


def mask_email(email: str) -> str:
    """Enmascaramiento PII Zero Trust para correo electrónico."""
    if not email or "@" not in str(email):
        return "***"
    local, domain = str(email).split("@", 1)
    visible = local[:2] if len(local) >= 2 else local[:1]
    return f"{visible}***@{domain}"


def mask_doc(num_doc: str) -> str:
    """Enmascaramiento parcial de documento de identidad (PII)."""
    s = str(num_doc).strip()
    if len(s) <= 4:
        return "****"
    return "*" * (len(s) - 4) + s[-4:]


def mask_natural_key(llave_natural: str) -> str:
    """Enmascara una llave natural tipo 'CC-1015423890' -> 'CC-******3890'."""
    if not llave_natural or "-" not in str(llave_natural):
        return mask_doc(str(llave_natural))
    doc_type, num = str(llave_natural).split("-", 1)
    return f"{doc_type}-{mask_doc(num)}"


def hash_natural_key(llave_natural: str) -> str:
    """Hash SHA-256 truncado (16 hex) para trazabilidad técnica Zero Trust en XREF."""
    return hashlib.sha256(str(llave_natural).strip().upper().encode("utf-8")).hexdigest()[:16]


def mask_phone(phone: str) -> str:
    """Enmascara teléfono dejando visibles únicamente los últimos 4 dígitos."""
    digits = re.sub(r"\D", "", str(phone or ""))
    if len(digits) < 4:
        return "***"
    return f"***-***-{digits[-4:]}"


def mask_address(address: str) -> str:
    """Enmascara dirección física preservando solo contexto geográfico no identificable."""
    s = str(address or "").strip()
    if not s:
        return "***"
    if "BOGOT" in s.upper():
        return "*** (Bogotá)"
    return "*** (Dirección protegida)"


def load_bronze() -> pd.DataFrame:
    """Carga los 3 archivos fuente en la capa Bronze con metadatos de linaje."""
    sources = [
        ("core_clientes.csv", "CORE_TRANSACCIONAL"),
        ("crm_clientes.csv", "CRM_COMERCIAL"),
        ("legado_clientes.csv", "SISTEMA_LEGADO"),
    ]
    frames = []
    for filename, sys_name in sources:
        path = os.path.join(DATA_DIR, filename)
        df = pd.read_csv(path, dtype=str).fillna("")
        df["sistema_origen"] = sys_name
        df["trust_score"] = TRUST_SCORES[sys_name]
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def apply_quality_gates(df_bronze: pd.DataFrame):
    """Evalúa las 6 dimensiones DAMA-DMBOK: Completitud, Validez, Consistencia, Exactitud, Oportunidad y Unicidad."""
    valid_records = []
    quarantine_records = []
    seen_intra_system = set()
    stale_count = 0
    intra_dups_count = 0
    today = date.today()

    for _, row in df_bronze.iterrows():
        errors = []
        dimensions = []
        warnings = []

        tipo_doc = str(row["tipo_doc"]).strip().upper()
        num_doc = str(row["num_doc"]).strip().upper()
        nombre = str(row["nombre_completo"]).strip()
        email = str(row["email"]).strip()
        telefono = str(row["telefono"]).strip()
        fecha_nac_str = str(row["fecha_nacimiento"]).strip()
        fecha_act_str = str(row["fecha_actualizacion"]).strip()

        # 1. Completitud (Bloqueante)
        if not tipo_doc or not num_doc:
            errors.append("CDE_NULL: tipo_doc o num_doc vacío")
            dimensions.append("Completitud")
        if not nombre:
            errors.append("CDE_NULL: nombre_completo vacío")
            dimensions.append("Completitud")

        # 2. Validez (Bloqueante)
        if tipo_doc and tipo_doc not in VALID_DOC_TYPES:
            errors.append(f"INVALID_DOMAIN: tipo_doc '{tipo_doc}' fuera de catálogo")
            dimensions.append("Validez")
        if email and not EMAIL_REGEX.match(email):
            errors.append(f"INVALID_FORMAT: email '{email}' no cumple RFC")
            dimensions.append("Validez")

        dob = None
        if fecha_nac_str:
            try:
                dob = datetime.strptime(fecha_nac_str, "%Y-%m-%d").date()
                if dob > today or dob.year < 1900:
                    errors.append(f"INVALID_RANGE: fecha_nacimiento '{fecha_nac_str}' fuera de rango")
                    dimensions.append("Validez")
            except ValueError:
                errors.append(f"INVALID_DATE: fecha_nacimiento '{fecha_nac_str}' inválida")
                dimensions.append("Validez")

        # 3. Consistencia lógica (Crítica -> Cuarentena)
        if str(row["estado_cliente"]).strip().upper() == "FALLECIDO" and str(row["tiene_producto_activo"]).strip().upper() == "SI":
            errors.append("INCONSISTENCY: Cliente FALLECIDO con producto ACTIVO")
            dimensions.append("Consistencia")

        # 4. Exactitud (Patrón de documento por tipo, longitud de teléfono y coherencia temporal)
        if tipo_doc in DOC_PATTERNS and num_doc and not DOC_PATTERNS[tipo_doc].match(num_doc):
            errors.append(f"ACCURACY_DOC: num_doc '{mask_doc(num_doc)}' no cumple formato exacto para {tipo_doc}")
            dimensions.append("Exactitud")
        if telefono:
            phone_digits = re.sub(r"\D", "", telefono)
            if not (7 <= len(phone_digits) <= 15):
                errors.append("ACCURACY_PHONE: telefono fuera de rango numérico válido (7-15 dígitos)")
                dimensions.append("Exactitud")

        # 5. Oportunidad (Timeliness: fecha válida, no futura y alerta de obsolescencia > MAX_STALE_DAYS)
        upd_date = None
        if fecha_act_str:
            try:
                upd_date = datetime.strptime(fecha_act_str, "%Y-%m-%d").date()
                if upd_date > today:
                    errors.append(f"TIMELINESS_FUTURE: fecha_actualizacion '{fecha_act_str}' es futura")
                    dimensions.append("Oportunidad")
                elif dob and upd_date < dob:
                    errors.append("ACCURACY_DATE: fecha_actualizacion anterior a fecha_nacimiento")
                    dimensions.append("Exactitud")
                elif (today - upd_date).days > MAX_STALE_DAYS:
                    stale_count += 1
                    warnings.append(f"STALE_RECORD: >{MAX_STALE_DAYS} días sin actualización")
            except ValueError:
                errors.append(f"TIMELINESS_INVALID: fecha_actualizacion '{fecha_act_str}' inválida")
                dimensions.append("Oportunidad")

        # 6. Unicidad (Duplicado exacto intra-sistema; la unicidad inter-sistemas se resuelve en MDM)
        llave_natural = f"{tipo_doc}-{num_doc}" if (tipo_doc and num_doc) else ""
        if llave_natural:
            intra_key = (row["sistema_origen"], llave_natural)
            if intra_key in seen_intra_system:
                intra_dups_count += 1
                errors.append("UNIQUENESS_INTRA: Registro duplicado exacto en el mismo sistema origen")
                dimensions.append("Unicidad")
            else:
                seen_intra_system.add(intra_key)

        rec = row.to_dict()
        if errors:
            rec["num_doc"] = mask_doc(num_doc) if num_doc else ""
            rec["email"] = mask_email(email) if email else ""
            rec["telefono"] = mask_phone(telefono) if telefono else ""
            rec["direccion"] = mask_address(rec["direccion"]) if rec["direccion"] else ""
            rec["dimension_fallida"] = " | ".join(sorted(set(dimensions)))
            rec["motivo_rechazo"] = " ; ".join(errors)
            rec["sla_remediacion"] = "MTTR < 24h (Data Steward)"
            quarantine_records.append(rec)
        else:
            rec["nombre_norm"] = normalize_text(nombre)
            rec["llave_natural"] = llave_natural
            rec["alerta_oportunidad"] = " ; ".join(warnings) if warnings else "VIGENTE"
            valid_records.append(rec)

    quality_stats = {
        "stale_records": stale_count,
        "intra_system_duplicates": intra_dups_count,
    }
    return pd.DataFrame(valid_records), pd.DataFrame(quarantine_records), quality_stats


def run_mdm_engine(df_silver: pd.DataFrame):
    """Ejecuta Match & Merge con bloqueo por conflicto de documento distinto y enmascaramiento Zero Trust."""
    df_sorted = df_silver.sort_values(
        by=["trust_score", "fecha_actualizacion"], ascending=[False, False]
    ).reset_index(drop=True)

    clusters = []
    gray_zone = []

    for _, row in df_sorted.iterrows():
        rec = row.to_dict()
        matched_cluster = None
        match_method = "NUEVO_CLUSTER"
        match_score = 1.00

        for cluster in clusters:
            anchor = cluster[0]

            # 1. Emparejamiento Determinístico (100% por llave natural idéntica)
            if rec["llave_natural"] == anchor["llave_natural"]:
                matched_cluster = cluster
                match_method = "DETERMINISTICO_ID"
                match_score = 1.00
                break

            # 2. Emparejamiento Probabilístico (misma fecha de nacimiento + similitud de nombre)
            if rec["fecha_nacimiento"] and rec["fecha_nacimiento"] == anchor["fecha_nacimiento"]:
                name_sim = similarity_score(rec["nombre_norm"], anchor["nombre_norm"])
                phone_bonus = 0.05 if (rec["telefono"] and rec["telefono"] == anchor["telefono"]) else 0.0
                score = min(1.0, round(name_sim + phone_bonus, 4))

                if score >= THRESHOLD_GRAY_ZONE:
                    # REGLA DE GOBIERNO MDM: Nunca hacer auto-merge si los documentos son distintos
                    if rec["llave_natural"] != anchor["llave_natural"]:
                        gray_zone.append({
                            "id_origen_candidato": rec["id_origen"],
                            "sistema_candidato": rec["sistema_origen"],
                            "nombre_candidato": rec["nombre_completo"],
                            "doc_candidato_enmascarado": mask_natural_key(rec["llave_natural"]),
                            "id_origen_maestro": anchor["id_origen"],
                            "sistema_maestro": anchor["sistema_origen"],
                            "nombre_maestro": anchor["nombre_completo"],
                            "doc_maestro_enmascarado": mask_natural_key(anchor["llave_natural"]),
                            "score_similitud": round(score * 100, 2),
                            "accion_requerida": "Conflicto de documento distinto — Revisión manual por Data Steward (Confirmar Merge o Separar)",
                        })
                    elif score >= THRESHOLD_AUTO_MERGE:
                        matched_cluster = cluster
                        match_method = "PROBABILISTICO_AUTO"
                        match_score = score
                        break
                    else:
                        gray_zone.append({
                            "id_origen_candidato": rec["id_origen"],
                            "sistema_candidato": rec["sistema_origen"],
                            "nombre_candidato": rec["nombre_completo"],
                            "doc_candidato_enmascarado": mask_natural_key(rec["llave_natural"]),
                            "id_origen_maestro": anchor["id_origen"],
                            "sistema_maestro": anchor["sistema_origen"],
                            "nombre_maestro": anchor["nombre_completo"],
                            "doc_maestro_enmascarado": mask_natural_key(anchor["llave_natural"]),
                            "score_similitud": round(score * 100, 2),
                            "accion_requerida": "Revisión manual por Data Steward (Confirmar Merge o Separar)",
                        })

        rec["metodo_match"] = match_method
        rec["score_match"] = round(match_score * 100, 2)

        if matched_cluster is not None:
            matched_cluster.append(rec)
        else:
            clusters.append([rec])

    # Construir Capa Gold (Golden Record + XREF) aplicando Reglas de Supervivencia + Zero Trust PII
    golden_records = []
    xref_records = []

    for idx, cluster in enumerate(clusters, start=1):
        golden_id = f"MDM-CLI-{idx:06d}"

        by_trust = sorted(cluster, key=lambda r: (r["trust_score"], r["fecha_actualizacion"]), reverse=True)
        by_recency = sorted(
            cluster,
            key=lambda r: (r["fecha_actualizacion"], r["trust_score"]),
            reverse=True,
        )

        primary = by_trust[0]
        contact_winner = next((r for r in by_recency if r["email"]), primary)
        phone_winner = next((r for r in by_recency if r["telefono"]), primary)
        address_winner = next((r for r in by_recency if r["direccion"]), primary)

        golden_records.append({
            "mdm_golden_id": golden_id,
            "tipo_doc": primary["tipo_doc"],
            "num_doc_enmascarado": mask_doc(primary["num_doc"]),
            "nombre_legal": primary["nombre_completo"],
            "fecha_nacimiento": primary["fecha_nacimiento"],
            "email_enmascarado": mask_email(contact_winner["email"]),
            "fuente_email": contact_winner["sistema_origen"],
            "telefono_enmascarado": mask_phone(phone_winner["telefono"]),
            "direccion_enmascarada": mask_address(address_winner["direccion"]),
            "estado_cliente": primary["estado_cliente"],
            "segmento": primary["segmento"],
            "fuente_autoritativa": primary["sistema_origen"],
            "registros_consolidados": len(cluster),
            "ultima_actualizacion": max(r["fecha_actualizacion"] for r in cluster),
        })

        for pos, r in enumerate(by_trust):
            xref_records.append({
                "mdm_golden_id": golden_id,
                "sistema_origen": r["sistema_origen"],
                "id_origen": r["id_origen"],
                "llave_natural_enmascarada": mask_natural_key(r["llave_natural"]),
                "llave_natural_hash": hash_natural_key(r["llave_natural"]),
                "trust_score": r["trust_score"],
                "rol_en_cluster": "PRIMARIO" if pos == 0 else "VINCULADO",
                "metodo_match": r["metodo_match"],
                "score_match_pct": r["score_match"],
                "fecha_actualizacion": r["fecha_actualizacion"],
            })

    return pd.DataFrame(golden_records), pd.DataFrame(xref_records), pd.DataFrame(gray_zone)


def generate_scorecard(df_bronze, df_silver, df_quarantine, df_golden, df_xref, df_gray, quality_stats):
    total_bronze = len(df_bronze)
    total_valid = len(df_silver)
    total_quarantine = len(df_quarantine)
    total_golden = len(df_golden)
    duplicados_resueltos = total_valid - total_golden
    pct_calidad_global = round((total_valid / total_bronze) * 100, 2) if total_bronze else 0.0

    rows_sys = []
    for sys_name in ["CORE_TRANSACCIONAL", "CRM_COMERCIAL", "SISTEMA_LEGADO"]:
        tot = len(df_bronze[df_bronze["sistema_origen"] == sys_name])
        rej = len(df_quarantine[df_quarantine["sistema_origen"] == sys_name]) if not df_quarantine.empty else 0
        ok = tot - rej
        pct = round((ok / tot) * 100, 2) if tot else 0.0
        rows_sys.append(f"| `{sys_name}` | {tot} | {ok} | {rej} | **{pct}%** |")

    md = f"""# Scorecard Automático de Calidad de Datos y MDM

**Fecha de ejecución:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Pipeline:** `run_mdm_pipeline.py` (Arquitectura Medallion: Bronze -> Quality Gates [6 Dimensiones DAMA] -> Silver MDM -> Gold Zero Trust)

## 1. Resumen Ejecutivo de Ejecución

| Métrica Clave | Valor Obtenido | Observación |
| :--- | :---: | :--- |
| **Registros ingresados (Bronze)** | **{total_bronze}** | Core (10), CRM (8), Legado (6) |
| **Registros aprobados (Quality Gates)** | **{total_valid}** | Índice de Calidad Global: **{pct_calidad_global}%** |
| **Registros enviados a Cuarentena** | **{total_quarantine}** | Bloqueados antes de contaminar Silver/Gold |
| **Alertas de Oportunidad (> {MAX_STALE_DAYS} días)** | **{quality_stats['stale_records']}** | Registros antiguos monitoreados sin pérdida de linaje |
| **Golden Records generados (Gold)** | **{total_golden}** | Vista Única de Cliente certificada |
| **Duplicados consolidados (Match & Merge)** | **{duplicados_resueltos}** | Fusiones determinísticas seguras (sin conflicto de ID) |
| **Casos en Zona Gris (Stewardship)** | **{len(df_gray)}** | Conflictos de documento distinto o similitud 80%–91% |

## 2. Cumplimiento de Calidad por Sistema Origen

| Sistema Origen | Total Bronze | Aprobados | En Cuarentena | % Calidad |
| :--- | :---: | :---: | :---: | :---: |
{chr(10).join(rows_sys)}

## 3. Cobertura de las 6 Dimensiones DAMA-DMBOK y Seguridad Zero Trust
* **6 Dimensiones activas en código:** Completitud, Validez, Consistencia, Exactitud (patrones de documento/teléfono), Oportunidad (fechas futuras y frescura > {MAX_STALE_DAYS} días) y Unicidad (control intra-sistema + consolidación MDM inter-sistemas).
* **PII protegido (*Zero Trust*):** `num_doc`, `email`, `telefono` y `direccion` salen enmascarados en `gold_clientes_golden_record.csv` y `cuarentena_rechazos.csv`; `gold_clientes_xref.csv` almacena únicamente `llave_natural_enmascarada` y `llave_natural_hash` (SHA-256).
* **Bloqueo de fusión por documento distinto:** Ningún par con documento de identidad diferente se fusiona automáticamente; todos escalan a `zona_gris_stewardship.csv` para decisión de Data Steward.
"""
    with open(os.path.join(OUTPUT_DIR, "scorecard_calidad.md"), "w", encoding="utf-8") as f:
        f.write(md)


def main():
    df_bronze = load_bronze()
    df_silver, df_quarantine, quality_stats = apply_quality_gates(df_bronze)
    df_golden, df_xref, df_gray = run_mdm_engine(df_silver)

    df_golden.to_csv(os.path.join(OUTPUT_DIR, "gold_clientes_golden_record.csv"), index=False, encoding="utf-8")
    df_xref.to_csv(os.path.join(OUTPUT_DIR, "gold_clientes_xref.csv"), index=False, encoding="utf-8")
    df_quarantine.to_csv(os.path.join(OUTPUT_DIR, "cuarentena_rechazos.csv"), index=False, encoding="utf-8")
    df_gray.to_csv(os.path.join(OUTPUT_DIR, "zona_gris_stewardship.csv"), index=False, encoding="utf-8")

    generate_scorecard(df_bronze, df_silver, df_quarantine, df_golden, df_xref, df_gray, quality_stats)
    print(
        f"Pipeline ejecutado con éxito: {len(df_bronze)} Bronze -> {len(df_silver)} Silver "
        f"-> {len(df_quarantine)} Cuarentena -> {len(df_golden)} Golden Records ({len(df_gray)} Zona Gris)."
    )


if __name__ == "__main__":
    main()