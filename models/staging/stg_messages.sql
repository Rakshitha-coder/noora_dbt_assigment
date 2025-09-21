-- Staging model for WhatsApp messages data
-- This model cleans and standardizes the raw messages data from WhatsApp intervention

with source_data as (
    select * from {{ source('raw_data', 'raw_messages') }}
),

cleaned_messages as (
    select
        id,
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
        uuid,
        inserted_at,
        updated_at
        
    from source_data
    where uuid is not null
)

select * from cleaned_messages
