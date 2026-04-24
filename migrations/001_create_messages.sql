-- Create messages table for storing conversation history
CREATE TABLE IF NOT EXISTS messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    user_id BIGINT NOT NULL,
    channel_id BIGINT NOT NULL,
    guild_id BIGINT,
    is_dm BOOLEAN NOT NULL,
    role VARCHAR(10) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL
);

-- Index for scoped retrieval (DMs by user, channels by channel_id)
CREATE INDEX IF NOT EXISTS idx_messages_scope
    ON messages (user_id, channel_id, is_dm);

-- Index for time-ordered retrieval
CREATE INDEX IF NOT EXISTS idx_messages_time
    ON messages (created_at DESC);

-- Index for guild-wide queries (optional, for future use)
CREATE INDEX IF NOT EXISTS idx_messages_guild
    ON messages (guild_id, is_dm)
    WHERE guild_id IS NOT NULL;
