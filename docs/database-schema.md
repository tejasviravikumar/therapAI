# Database and privacy

The existing database uses the existing `users`, `conversations`, `messages`, and `user_settings` tables. `user_settings.privacy_settings.save_conversations` gates persistent chat as before. Message routes check ownership through the authenticated JWT user. Deleting a conversation cascades to its messages.

Migration `0002_ml_records` adds UUID-keyed `emotion_predictions` and `model_versions`; prediction rows deliberately contain probabilities and model metadata, not message text. Prediction rows are not written by default. Any future write must check explicit consent and should be deleted with the user or conversation. Retention for persistent conversation text follows the user's save preference and explicit deletion; temporary context expires after inactivity and can be cleared by deleting the session.

For compatibility, existing user and conversation primary keys remain integers. Do not change the current auth/database architecture as part of ML deployment. Keep the Supabase PostgreSQL URL and JWT secret on the server only. Never put service credentials in the frontend or log sensitive message text.
