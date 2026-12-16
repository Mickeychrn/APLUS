"""生成不含凭证、虚拟环境与数据库配置的服务器源码部署包。"""

import tarfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FILES = (
    "Dockerfile",
    ".dockerignore",
    "compose.app.yaml",
    "requirements.txt",
    "main.py",
    "README.md",
    "DEPLOY.md",
    ".env.example",
)


def build_package() -> Path:
    output = PROJECT_ROOT / "dist" / "aplus-release.tar.gz"
    output.parent.mkdir(exist_ok=True)
    with tarfile.open(output, "w:gz") as archive:
        for name in FILES:
            archive.add(PROJECT_ROOT / name, arcname=name)
        for path in sorted((PROJECT_ROOT / "app").rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix in {
                ".py", ".html", ".css", ".js"
            }:
                archive.add(path, arcname=path.relative_to(PROJECT_ROOT).as_posix())
    return output


if __name__ == "__main__":
    print(build_package())
