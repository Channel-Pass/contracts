# ChannelPass Contracts

Открытая библиотека Protocol Buffers и gRPC для Rust и Python под лицензией MIT.
Обе библиотеки генерируются из одного контракта в
`proto/channelpass_contracts/demo/v1/demo.proto`. Контракт содержит `Ping` и `Echo`.

## Rust

```bash
cargo add channelpass-contracts
cargo test --workspace --locked
```

Типы, клиент и сервер доступны через `channelpass_contracts::demo::v1`.
Cargo генерирует их при сборке. Компилятор `protoc` поставляется вместе с
зависимостью сборки.

## Python

```bash
python -m pip install channelpass-contracts
```

```python
from channelpass_contracts.demo.v1 import demo_pb2, demo_pb2_grpc
```

Wheel содержит сообщения и gRPC-заглушки. Для локальной проверки соберите и
установите wheel, затем запустите тесты:

```bash
python -m pip install build
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -p 'test_*.py'
```

## GitHub Actions

Push в `dev` и pull request в `main` или `dev` запускают проверки. Push в
`main` или ручной запуск workflow проверяет библиотеки, синхронизирует версии
Cargo и Python, создаёт тег `vX.Y.Z`, публикует crate, Python-дистрибутивы и
GHCR-образ с артефактами и создаёт GitHub Release.

Для публикации добавьте секреты `CARGO_REGISTRY_TOKEN` и `PYPI_API_TOKEN`.
Для GHCR workflow использует штатный `GITHUB_TOKEN`. Если правила ветки
`main` запрещают автоматический коммит версии, обновляйте версии в
`Cargo.toml`, `Cargo.lock` и `pyproject.toml` в pull request.
