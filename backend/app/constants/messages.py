"""Error messages"""

from app.constants.errors import ErrorCode

ERROR_MESSAGES = {
    ErrorCode.INVALID_CREDENTIALS: "ユーザー名またはパスワードが無効です",
    ErrorCode.TOKEN_EXPIRED: "{token_type}トークンの有効期限が切れています",
    ErrorCode.TOKEN_INVALID: "無効な{token_type}トークン",
    ErrorCode.UNAUTHORIZED: "認可されていません",
    ErrorCode.FORBIDDEN: "アクセスが禁止されています",
    ErrorCode.VALIDATION_ERROR: "検証エラー",
    ErrorCode.MISSING_FIELD: "必須フィールド'{field}'が見つかりません",
    ErrorCode.INVALID_EMAIL: "無効なメールアドレス: '{email}'",
    ErrorCode.INVALID_PASSWORD: "パスワードが要件を満たしていません",
    ErrorCode.INVALID_INPUT: "無効な入力が提供されました",
    ErrorCode.NOT_FOUND: "リソース'{resource_type}'が見つかりません",
    ErrorCode.CONFLICT: "リソースの競合",
    ErrorCode.ALREADY_EXISTS: "リソース'{resource_type}'は既に存在します",
    ErrorCode.RESOURCE_DELETED: "リソース'{resource_type}'は削除されています",
    ErrorCode.RATE_LIMIT_EXCEEDED: "レート制限に達しました",
    ErrorCode.TOO_MANY_REQUESTS: "リクエストが多すぎます",
    ErrorCode.INTERNAL_SERVER_ERROR: "内部サーバーエラー",
    ErrorCode.SERVICE_UNAVAILABLE: "サービスは利用できません",
    ErrorCode.DATABASE_ERROR: "データベースエラーが発生しました",
    ErrorCode.EXTERNAL_SERVICE_ERROR: "外部サービス'{service_name}'エラー",
    ErrorCode.INVALID_STATE: "無効な状態",
    ErrorCode.OPERATION_NOT_ALLOWED: "操作は許可されていません",
    ErrorCode.BUSINESS_RULE_VIOLATION: "ビジネスルール違反",
}
