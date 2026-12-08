fraud-risk-data-platform/
├── dashboard/
│   └── app.py                                     # Streamlit fraud & risk monitoring UI
├── dbt_fraud_platform/
│   ├── dbt_project.yml                            # dbt layer materialization & schema routing
│   ├── profiles.yml                               # BigQuery OAuth target configuration
│   ├── macros/
│   │   └── generate_schema_name.sql               # Exact BigQuery dataset routing macro
│   └── models/
│       ├── staging/
│       │   ├── sources.yml                        # Raw BigQuery source declaration
│       │   ├── schema.yml                         # Staging data quality tests
│       │   └── stg_payments.sql                   # Cleaning, casting, deduplication
│       ├── intermediate/
│       │   └── int_customer_payment_features.sql  # Window-based behavioral features
│       └── marts/
│           └── fct_fraud_risk_payments.sql        # Auditable fraud scoring mart
├── docs/
│   ├── architecture.md                            # Sequence diagram & window-frame specs
│   └── screenshots/                               # Dashboard UI captures
├── ingestion/
│   └── generator.py                               # Synthetic payment & fraud scenario generator
├── warehouse/
│   └── load_raw_payments.py                       # GCS NDJSON upload & BigQuery load script
├── .env.example                                   # Environment configuration template
├── requirements.txt                               # Python dependencies
└── README.md                                      # Project documentation & architecture