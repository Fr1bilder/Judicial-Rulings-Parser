import os
from dataclasses import dataclass, field


@dataclass
class ProjectSettings:
    db_kind: str = "sqlite"
    db_hostname: str = "localhost"
    db_port_num: int = 5432
    db_schema: str = "legal_db"
    db_username: str = "postgres"
    db_pass: str = "postgres"
    rulings_dir: str = field(
        default_factory=lambda: os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data",
        )
    )
    driver_path: str = "chromedriver"

    @property
    def connection_string(self) -> str:
        if self.db_kind == "postgresql":
            return (
                f"postgresql+psycopg2://{self.db_username}:{self.db_pass}"
                f"@{self.db_hostname}:{self.db_port_num}/{self.db_schema}"
            )
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return f"sqlite:///{os.path.join(base, f'{self.db_schema}.db')}"

    @classmethod
    def from_env(cls) -> "ProjectSettings":
        default_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data",
        )
        return cls(
            db_kind=os.getenv("DB_KIND", "sqlite"),
            db_hostname=os.getenv("DB_HOSTNAME", "localhost"),
            db_port_num=int(os.getenv("DB_PORT_NUM", "5432")),
            db_schema=os.getenv("DB_SCHEMA", "legal_db"),
            db_username=os.getenv("DB_USERNAME", "postgres"),
            db_pass=os.getenv("DB_PASS", "postgres"),
            rulings_dir=os.getenv("RULINGS_DIR", default_dir),
        )


cfg = ProjectSettings.from_env()
