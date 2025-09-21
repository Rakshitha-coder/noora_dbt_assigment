-- Staging model for WhatsApp message statuses data
-- This model cleans and standardizes the raw statuses data from WhatsApp intervention

with source_data as (
    select * from {{ source('raw_data', 'raw_statuses') }}
),

cleaned_statuses as (
    select
        id,
        status,
        timestamp,
        uuid,
        message_uuid,
        number_id,
        inserted_at,
        updated_at,
        
        -- Essential derived fields for the final model
        case 
            when status = 'read' then 1
            else 0
        end as is_read,
        
        case 
            when status in ('read', 'delivered') then 1
            else 0
        end as is_delivered,
        
        case 
            when status = 'failed' then 1
            else 0
        end as is_failed
        
    from source_data
    where status is not null
      and message_uuid is not null
)

select * from cleaned_statuses
