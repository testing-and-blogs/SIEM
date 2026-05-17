from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(case_sensitive=False, extra="ignore")

    app_name: str = "SIEM Management API"
    environment: str = "development"
    timezone: str = "UTC"

    management_database_url: str = "postgresql+psycopg://monitoring:change-me@management-postgres:5432/monitoring"

    auth_enabled: bool = True
    keycloak_url: str = "http://keycloak:8080"
    keycloak_realm: str = "siem-platform"
    keycloak_audience: str = "management-api"
    keycloak_algorithms: str = "RS256"

    @property
    def sqlalchemy_database_url(self) -> str:
        return self.management_database_url

    @property
    def keycloak_issuer(self) -> str:
        return f"{self.keycloak_url}/realms/{self.keycloak_realm}"

    @property
    def keycloak_jwks_url(self) -> str:
        return f"{self.keycloak_issuer}/protocol/openid-connect/certs"


@lru_cache
def get_settings() -> Settings:
    return Settings()
