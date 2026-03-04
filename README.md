# Stateful AI Agents with Azure Durable Functions (Python)

Azure Durable Functions + Agent Framework を使って、**会話状態（スレッド）を Durable Entity に保持する AI エージェント**を動かすサンプルです。

このリポジトリには 2 つのサンプルがあります。

- `durable_functions_1/`
  - 単一エージェント（`OperatorAgent`）
  - HTTP でオーケストレーターを開始し、ステータスURLを返す（非同期ポーリング型）
- `durable_functions_2/`
  - `OperatorAgent` に加えて、複数エージェントのワークフロー（`ResearchWorkflowAgent`）
  - HTTP で開始後、完了まで待機して結果を返す（待機型）
  - OpenTelemetry（OTLP/Console）出力をオプションで有効化

---

## 前提条件

- Python 3.12
- Azure Functions Core Tools v4（`func` コマンド）
- ストレージ
  - ローカル開発: Azurite（推奨）
  - もしくは Azure Storage の接続文字列
- LLM（Azure OpenAI など）のエンドポイント/キー

---

## セットアップ（共通）

各サンプル配下で実行します。

```bash
cd durable_functions_1
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`durable_functions_2/` も同様です。

---

## 設定（共通）

`local.settings.json` の以下を自分の環境に合わせて設定します。

- `LLM_ENDPOINT`
  - 例: `https://<your-resource-name>.openai.azure.com/openai/deployments/<your-deployment-name>`
- `LLM_API_KEY`
- `LLM_MODEL_ID`
  - 例: `<your-deployment-name>`

ストレージエミュレーターを使う場合は以下を前提にしています。

- `AzureWebJobsStorage`: `UseDevelopmentStorage=true`

Azurite を使う例（Docker）:

```bash
docker run --rm -p 10000:10000 -p 10001:10001 -p 10002:10002 \
  mcr.microsoft.com/azure-storage/azurite
```

---

## 実行: durable_functions_1（非同期ポーリング型）

```bash
cd durable_functions_1
func start --verbose --port 7071
```

### API (durable_functions_1)

- HTTP Start
  - `POST http://localhost:7071/api/operator/operator_orchestration`

リクエスト例:

```json
{
  "user_id": "test_user",
  "input": "こんにちは。今日の予定を整理して",
  "timestamp": "2026-03-04T00:00:00+09:00"
}
```

レスポンスは Durable Functions のチェック用 URL を返します（`statusQueryGetUri` 等）。

---

## 実行: durable_functions_2（待機型 + ResearchWorkflow）

```bash
cd durable_functions_2
func start --verbose --port 7074
```

### API (durable_functions_2)

- Operator
  - `POST http://localhost:7074/api/operator/operator_orchestration`
- Research workflow
  - `POST http://localhost:7074/api/operator/research_workflow_orchestration`

`durable_functions_2/test.http` に呼び出し例があります（VS Code の REST Client 等で実行）。

レスポンス例（概略）:

```json
{
  "response": "...",
  "usage_details": null,
  "created_at": "..."
}
```

---

## 会話状態（セッション）について

- リクエストの `user_id` をキーとして Durable Entity `Session` を参照します
- `Session` には LLM スレッド識別子（`session_id`）を保持し、次回リクエストで同一スレッドに継続します
- 応答に `bye` が含まれると完了扱いになり、セッションを終了（deactivate）します

---

## OpenTelemetry（durable_functions_2 のみ）

`durable_functions_2/common/otel_utils.py` で以下の環境変数により出力を切り替えます。

- `ENABLE_CONSOLE_EXPORTERS`: `true` で Console exporter を有効化
- `ENABLE_OTLP_EXPORTERS`: `true` で OTLP/HTTP exporter を有効化

> 既定の OTLP エンドポイントは `http://aspire:18890` を前提にしています。ローカルで単純に動かすだけなら `ENABLE_OTLP_EXPORTERS=false` を推奨します。

---

## ディレクトリ構成（概要）

- `function_app.py`: Functions エントリポイント（`AgentFunctionApp` を構成）
- `applications/apps/`: HTTP ルート + orchestrator/activity/entity の登録
- `applications/orchestrators/`: Durable Orchestrator 実装
- `activities/`: Activity 実装（例: 完了判定）
- `entities/`: Durable Entity（セッション保持）
- `agents/`: Agent 定義（Operator / ResearchWorkflow）
- `schemas/`: リクエスト/エンティティの Pydantic スキーマ
