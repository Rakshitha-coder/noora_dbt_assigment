-- Simplified transformed model combining messages and status data
-- This model focuses only on the essential requirements from the assignment

with messages as (
    select * from {{ ref('stg_messages') }}
),

statuses as (
    select * from {{ ref('stg_statuses') }}
),

-- Get the latest status for each message
-- Note: message_uuid in statuses table references uuid in messages table
latest_statuses as (
    select 
        message_uuid,
        status as latest_status,
        timestamp as latest_status_timestamp,
        is_read,
        is_delivered,
        is_failed,
        row_number() over (partition by message_uuid order by timestamp desc) as rn
    from statuses
),

-- Combine messages with their latest status
messages_with_latest_status as (
    select
        m.*,
        ls.latest_status,
        ls.latest_status_timestamp,
        ls.is_read as is_latest_read,
        ls.is_delivered as is_latest_delivered,
        ls.is_failed as is_latest_failed
    from messages m
    left join latest_statuses ls
        on m.uuid = ls.message_uuid
        and ls.rn = 1
),

final as (
    select
        -- Core message fields
        id as message_id,
        uuid as message_uuid,
        content,
        message_type,
        masked_addressee,
        masked_from_addr,
        direction,
        external_id,
        external_timestamp,
        is_deleted,
        last_status,
        last_status_timestamp,
        rendered_content,
        inserted_at,
        updated_at,
        
        -- Essential derived fields for visualizations
        {{ get_message_content('direction', 'content', 'rendered_content') }} as message_content,
        
        {{ get_user_id('direction', 'masked_from_addr', 'masked_addressee') }} as user_id,
        
        -- Latest status fields
        latest_status,
        latest_status_timestamp,
        is_latest_read,
        is_latest_delivered,
        is_latest_failed
        
    from messages_with_latest_status
)

select * from final
