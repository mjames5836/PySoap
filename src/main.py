import os
import polars as pl
from datetime import datetime, timedelta
from pydantic import ValidationError
from models import CleanedRecord  # Ensure models.py is in the same folder

def run_pysoap_engine():
    # --- 1. USER CONFIGURATION (Flexibility) ---
    # These can be set in IntelliJ Environment Variables
    input_path = "data/raw/dirty_data.csv"
    output_path = "data/processed/clean_data.csv"

    # TTL: How many days until data is considered "stale"
    ttl_days = int(os.getenv("TTL_DAYS", 365))

    # Deduplication: Which columns define a unique record?
    dedupe_keys = os.getenv("DEDUPE_KEYS", "id").split(",")

    cutoff_date = datetime.now().date() - timedelta(days=ttl_days)

    print(f"🧼 PySoap: Initializing Engine...")
    print(f"⚙️ Config: TTL={ttl_days} days | Keys={dedupe_keys}")

    # --- 2. EXTRACTION ---
    if not os.path.exists(input_path):
        print(f"❌ Error: Input file {input_path} not found.")
        return

    # Load data and ensure dates are parsed correctly for Polars
    raw_df = pl.read_csv(input_path).with_columns(
        pl.col("last_accessed").str.to_date("%Y-%m-%d", strict=False)
    )
    initial_count = len(raw_df)

    # --- 3. VALIDATION (The Pydantic Bouncer) ---
    valid_records = []
    invalid_count = 0

    print("🛡️  Running Pydantic Integrity Checks...")
    for row in raw_df.to_dicts():
        try:
            # Pydantic validates types, ranges (id > 0), and enums (status)
            validated = CleanedRecord(**row)
            valid_records.append(validated.model_dump())
        except ValidationError:
            invalid_count += 1
            # In a real app, you'd log the specific error 'e' here
            continue

    if not valid_records:
        print("🛑 Aborting: No valid records found after Pydantic check.")
        return

    # Convert validated data back to Polars for high-speed processing
    df = pl.DataFrame(valid_records)

    # --- 4. TRANSFORMATION (High-Speed Dedupe & TTL) ---
    # We use Polars' Lazy API style here for efficiency
    processed_df = (
        df.unique(subset=dedupe_keys, keep="first")
        .filter(pl.col("last_accessed") >= cutoff_date)
    )

    # --- 5. LOADING ---
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    processed_df.write_csv(output_path)

    # --- 6. FINAL REPORT ---
    final_count = len(processed_df)
    print(f"\n--- ✨ PySoap Run Summary ---")
    print(f"📥 Total Raw Records:   {initial_count}")
    print(f"🛡️  Failed Validation:  {invalid_count}")
    print(f"✂️  Duplicates/Stale:   {len(valid_records) - final_count}")
    print(f"📤 Final Clean Records: {final_count}")
    print(f"✅ Output saved to: {output_path}")

if __name__ == "__main__":
    run_pysoap_engine()