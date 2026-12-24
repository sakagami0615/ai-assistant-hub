# ToDo List

Python 3.14、Django、SQLiteで動作する個人向けToDoリストです。実行環境はDocker Compose内で完結します。

## 開発コマンド

```bash
docker compose build
docker compose up
```

既定ではホストの`127.0.0.1`のみへバインドされ、`DEBUG=False`・非rootユーザー・全Linuxケーパビリティ削除（`cap_drop: [ALL]`）・`no-new-privileges:true`のGunicorn + WhiteNoiseで起動します。ブラウザで <http://localhost:8000/> を開きます。SQLiteデータは`todo_data`名前付きボリュームに保存されます。

ホストの8000番ポートが使用中の場合は、`TODO_PORT`で公開ポートを変更できます。コンテナ内部のポートは8000のままです。

```bash
TODO_PORT=8080 docker compose up
```

この場合は <http://localhost:8080/> を開きます。

ローカル開発時のみデバッグ画面を有効にしたい場合は、`DJANGO_DEBUG=true`を指定します（`DJANGO_ALLOWED_HOSTS`に非ローカルホストが設定されている場合はエラーになります）。

```bash
DJANGO_DEBUG=true docker compose up
```

## 同じネットワーク内のPCから開く

既定では`127.0.0.1`のみへ公開され、Djangoも`localhost`と`127.0.0.1`のみを許可します。同じLAN内の別PCから開く場合は、以下の3点を明示的に指定してください。

- `TODO_BIND_HOST=0.0.0.0`（または公開先インターフェースのIP）
- `DJANGO_ALLOWED_HOSTS`（サイトを動かすPCのIPアドレスやホスト名）
- `DJANGO_SECRET_KEY`（32文字以上の十分にランダムなシークレットキー。未指定または既知プレースホルダの場合は起動を拒否します）

```bash
DJANGO_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')" \
TODO_BIND_HOST=0.0.0.0 \
DJANGO_ALLOWED_HOSTS=192.168.1.10 \
TODO_PORT=8080 \
docker compose up
```

別のPCのブラウザから <http://192.168.1.10:8080/> を開きます。`192.168.1.10`は、実際にサイトを動かすPCのIPアドレスへ置き換えてください。

複数のIPアドレスやホスト名を許可する場合は、カンマで区切ります。

```bash
DJANGO_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')" \
TODO_BIND_HOST=0.0.0.0 \
DJANGO_ALLOWED_HOSTS=192.168.1.10,todo-pc.local \
docker compose up
```

> **注意**: 同一LAN内へ公開する運用では、`DJANGO_DEBUG=true`を有効にしないでください（非ローカルホスト設定時は自動的に起動を拒否します）。また、管理画面（`/admin/`）は無効化しています。

## テスト・静的検査・停止

```bash
docker compose run --rm web uv run python manage.py test
docker compose run --rm web uv run ruff check .
docker compose down
```
