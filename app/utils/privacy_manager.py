import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

PRIVACY_CONFIG_FILE = (
    BASE_DIR / "config/privacy_config.json"
)

PRIVACY_MANAGER_VERSION = "1.0"


def load_privacy_config():

    if not PRIVACY_CONFIG_FILE.is_file():

        raise FileNotFoundError(
            "Privacy configuration unavailable."
        )

    with PRIVACY_CONFIG_FILE.open(
        "r", encoding="utf-8"
    ) as file:

        config = json.load(file)

    validate_privacy_config(config)

    return config


def validate_privacy_config(config):

    if not isinstance(config, dict):

        raise ValueError(
            "Invalid privacy configuration."
        )

    required_sections = [
        "consent",
        "data_storage",
        "sensitive_data",
        "url_safety",
        "report_export",
        "safety"
    ]

    for section in required_sections:

        if not isinstance(
            config.get(section), dict
        ):

            raise ValueError(
                f"Missing section: {section}"
            )

    required_false = {
        "consent": [
            "default_analysis_consent",
            "default_history_consent",
            "default_export_consent"
        ],

        "data_storage": [
            "history_enabled_by_default",
            "store_original_messages",
            "store_raw_urls",
            "store_matched_evidence",
            "automatic_disk_storage"
        ],

        "sensitive_data": [
            "log_original_input"
        ],

        "url_safety": [
            "allow_website_visits",
            "allow_automatic_url_opening",
            "allow_clickable_suspicious_urls"
        ],

        "report_export": [
            "include_original_message",
            "include_raw_urls",
            "include_matched_evidence"
        ],

        "safety": [
            "allow_automatic_blocking",
            "allow_declare_safe",
            "calibrated_probability",
            "real_world_accuracy_established",
            "production_ready"
        ]
    }

    required_true = {
        "consent": [
            "require_analysis_consent",
            "require_history_consent",
            "require_export_consent",
            "allow_consent_withdrawal"
        ],

        "data_storage": [
            "allow_clear_history",
            "allow_delete_individual_record",
            "allow_clear_current_analysis"
        ],

        "sensitive_data": [
            "protection_enabled",
            "mask_sensitive_display",
            "mask_exported_sensitive_data"
        ],

        "url_safety": [
            "offline_analysis_only",
            "show_independent_url_warning"
        ],

        "report_export": [
            "require_explicit_consent",
            "metadata_only",
            "generate_in_memory",
            "prevent_csv_formula_injection"
        ],

        "safety": [
            "require_research_warning",
            "require_low_risk_disclaimer"
        ]
    }

    for expected, policies in [
        (False, required_false),
        (True, required_true)
    ]:

        for section, fields in policies.items():

            for field in fields:

                if config[section].get(field) is not expected:

                    raise ValueError(
                        f"Unsafe configuration: "
                        f"{section}.{field}"
                    )

    storage = config["data_storage"]

    if storage.get("storage_mode") != "session_only":

        raise ValueError(
            "Unsupported storage mode."
        )

    limit = storage.get(
        "maximum_history_records"
    )

    if type(limit) is not int or not 1 <= limit <= 100:

        raise ValueError(
            "Invalid history limit."
        )

    if config["url_safety"].get(
        "elevated_url_warning_threshold"
    ) != 60:

        raise ValueError(
            "Unexpected URL warning threshold."
        )

    if config.get(
        "deployment_mode"
    ) != "research_prototype":

        raise ValueError(
            "Unsupported deployment mode."
        )

    formats = config["report_export"].get(
        "allowed_formats"
    )

    if formats != ["PDF", "CSV", "JSON"]:

        raise ValueError(
            "Unexpected export formats."
        )

    return True


def get_privacy_policy_summary():

    config = load_privacy_config()

    return {
        "privacy_manager_version":
            PRIVACY_MANAGER_VERSION,

        "policy_version":
            config["privacy_policy_version"],

        "configuration_validation": "PASSED",

        "storage_mode":
            config["data_storage"]["storage_mode"],

        "analysis_consent_required":
            config["consent"]["require_analysis_consent"],

        "history_consent_required":
            config["consent"]["require_history_consent"],

        "history_enabled_by_default":
            config["data_storage"][
                "history_enabled_by_default"
            ],

        "export_consent_required":
            config["consent"]["require_export_consent"],

        "automatic_disk_storage":
            config["data_storage"][
                "automatic_disk_storage"
            ],

        "sensitive_data_protection_policy":
            config["sensitive_data"][
                "protection_enabled"
            ],

        "offline_url_analysis":
            config["url_safety"][
                "offline_analysis_only"
            ],

        "automatic_blocking":
            config["safety"][
                "allow_automatic_blocking"
            ],

        "production_ready":
            config["safety"]["production_ready"],

        "runtime_enforcement_verified": False,

        "deployment_mode":
            config["deployment_mode"]
    }


if __name__ == "__main__":

    summary = get_privacy_policy_summary()

    print("\n===== PRIVACY CONFIGURATION =====")

    for key, value in summary.items():

        print(f"{key}: {value}")

    print(
        "\nPrivacy Configuration Validation: PASSED"
    )
