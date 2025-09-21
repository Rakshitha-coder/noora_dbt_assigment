-- Duplicate Message Analysis
-- This query specifically focuses on detecting duplicate messages based on content and timing

with message_groups as (
    select 
        message_content,
        user_id,
        direction,
        count(*) as message_count,
        array_agg(message_uuid order by inserted_at) as message_uuids,
        array_agg(message_id order by inserted_at) as message_ids,
        array_agg(inserted_at order by inserted_at) as timestamps,
        min(inserted_at) as first_message_time,
        max(inserted_at) as last_message_time,
        timestamp_diff(max(inserted_at), min(inserted_at), second) as time_span_seconds
    from {{ ref('messages_transformed') }}
    where message_content is not null 
      and message_content != ''
    group by message_content, user_id, direction
    having count(*) > 1
),

duplicate_analysis as (
    select 
        message_content,
        user_id,
        direction,
        message_count,
        message_uuids,
        message_ids,
        timestamps,
        first_message_time,
        last_message_time,
        time_span_seconds,
        
        -- Classification of duplicates
        case 
            when time_span_seconds <= 30 then 'exact_duplicate'
            when time_span_seconds <= 300 then 'near_duplicate'  -- 5 minutes
            when time_span_seconds <= 3600 then 'possible_duplicate'  -- 1 hour
            else 'likely_different_messages'
        end as duplicate_type,
        
        -- Risk assessment
        case 
            when time_span_seconds <= 30 and message_count > 2 then 'high_risk'
            when time_span_seconds <= 300 and message_count > 2 then 'medium_risk'
            when time_span_seconds <= 3600 then 'low_risk'
            else 'minimal_risk'
        end as risk_level
        
    from message_groups
)

select 
    *,
    -- Additional metrics
    round(time_span_seconds / 60.0, 2) as time_span_minutes,
    round(time_span_seconds / 3600.0, 2) as time_span_hours,
    
    -- Flag for manual review
    case 
        when risk_level in ('high_risk', 'medium_risk') then true
        else false
    end as requires_review
    
from duplicate_analysis
order by risk_level desc, message_count desc, time_span_seconds asc
