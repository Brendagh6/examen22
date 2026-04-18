import os


class Settings:
    def __init__(self) -> None:
        self.env = os.getenv("ENV", "dev")
        self.app_name = os.getenv("APP_NAME", "Examen Tecnico Backend 2")

        self.auth_provider = os.getenv("AUTH_PROVIDER", "local")  # local | cognito

        self.jwt_secret = os.getenv("JWT_SECRET", "change-me")
        self.jwt_alg = os.getenv("JWT_ALG", "HS256")
        self.jwt_expire_minutes = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

        self.database_url = os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg2://examen:examen@localhost:5432/examen",
        )
        self.db_sslmode = os.getenv("DB_SSLMODE") or None
        self.db_sslrootcert = os.getenv("DB_SSLROOTCERT") or None

        self.cognito_region = os.getenv("COGNITO_REGION") or None
        self.cognito_user_pool_id = os.getenv("COGNITO_USER_POOL_ID") or None
        self.cognito_app_client_id = os.getenv("COGNITO_APP_CLIENT_ID") or None
        self.cognito_issuer = (
            f"https://cognito-idp.{self.cognito_region}.amazonaws.com/{self.cognito_user_pool_id}"
            if self.cognito_region and self.cognito_user_pool_id
            else None
        )


settings = Settings()

