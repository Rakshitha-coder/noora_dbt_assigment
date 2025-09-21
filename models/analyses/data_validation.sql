-- Data Validation Queries for WhatsApp Message Data
-- This file contains queries to detect data quality issues and validate the transformed data

-- 1. Detect duplicate records based on identical content and similar timestamps
with duplicate_detection as (
    select 
        message_content,
        user_id,
        direction,
        inserted_at,
        count(*) as duplicate_count,
        array_agg(message_uuid) as duplicate_uuids,
        array_agg(message_id) as duplicate_ids,
        min(inserted_at) as first_occurrence,
        max(inserted_at) as last_occurrence,
        timestamp_diff(max(inserted_at), min(inserted_at), minute) as time_diff_minutes
    from {{ ref('messages_transformed') }}
    where message_content is not null
    group by message_content, user_id, direction, inserted_at
    having count(*) > 1
)

select 
    'duplicate_messages' as validation_type,
    message_content,
    user_id,
    direction,
    duplicate_count,
    duplicate_uuids,
    duplicate_ids,
    first_occurrence,
    last_occurrence,
    time_diff_minutes,
    case 
        when time_diff_minutes <= 5 then 'potential_duplicate'
        when time_diff_minutes <= 60 then 'possible_duplicate'
        else 'likely_different_messages'
    end as duplicate_confidence
from duplicate_detection

union all

-- 2. Check for messages with missing critical fields
select 
    'missing_critical_fields' as validation_type,
    message_content,
    user_id,
    direction,
    1 as duplicate_count,
    [message_uuid] as duplicate_uuids,
    [message_id] as duplicate_ids,
    inserted_at as first_occurrence,
    inserted_at as last_occurrence,
    0 as time_diff_minutes,
    case 
        when message_uuid is null then 'missing_uuid'
        when user_id is null then 'missing_user_id'
        when direction is null then 'missing_direction'
        when inserted_at is null then 'missing_timestamp'
        when message_content is null or message_content = '' then 'missing_content'
        else 'other_issue'
    end as duplicate_confidence
from {{ ref('messages_transformed') }}
where message_uuid is null 
   or user_id is null 
   or direction is null 
   or inserted_at is null
   or message_content is null 
   or message_content = ''

union all

-- 3. Check for inconsistent status information
select 
    'inconsistent_status' as validation_type,
    message_content,
    user_id,
    direction,
    1 as duplicate_count,
    [message_uuid] as duplicate_uuids,
    [message_id] as duplicate_ids,
    inserted_at as first_occurrence,
    inserted_at as last_occurrence,
    0 as time_diff_minutes,
    case 
        when latest_status is null and direction = 'outbound' then 'missing_outbound_status'
        when latest_status = 'failed' and is_latest_delivered = 1 then 'failed_but_delivered'
        when latest_status = 'read' and is_latest_delivered = 0 then 'read_but_not_delivered'
        when latest_status_timestamp < inserted_at then 'status_before_message'
        else 'other_status_issue'
    end as duplicate_confidence
from {{ ref('messages_transformed') }}
where (latest_status is null and direction = 'outbound')
   or (latest_status = 'failed' and is_latest_delivered = 1)
   or (latest_status = 'read' and is_latest_delivered = 0)
   or (latest_status_timestamp < inserted_at)

union all

-- 4. Check for data quality issues with timestamps
select 
    'timestamp_issues' as validation_type,
    message_content,
    user_id,
    direction,
    1 as duplicate_count,
    [message_uuid] as duplicate_uuids,
    [message_id] as duplicate_ids,
    inserted_at as first_occurrence,
    inserted_at as last_occurrence,
    0 as time_diff_minutes,
    case 
        when external_timestamp > inserted_at + interval 1 hour then 'external_timestamp_future'
        when external_timestamp < inserted_at - interval 1 hour then 'external_timestamp_past'
        when updated_at < inserted_at then 'updated_before_inserted'
        when latest_status_timestamp > current_timestamp() then 'status_in_future'
        else 'other_timestamp_issue'
    end as duplicate_confidence
from {{ ref('messages_transformed') }}
where (external_timestamp > inserted_at + interval 1 hour)
   or (external_timestamp < inserted_at - interval 1 hour)
   or (updated_at < inserted_at)
   or (latest_status_timestamp > current_timestamp())

union all

-- 5. Check for unusual message patterns
select 
    'unusual_patterns' as validation_type,
    message_content,
    user_id,
    direction,
    1 as duplicate_count,
    [message_uuid] as duplicate_uuids,
    [message_id] as duplicate_ids,
    inserted_at as first_occurrence,
    inserted_at as last_occurrence,
    0 as time_diff_minutes,
    case 
        when length(message_content) > 1000 then 'very_long_message'
        when length(message_content) = 0 then 'empty_message'
        when message_content like '%test%' or message_content like '%TEST%' then 'test_message'
        when user_id like '%bot%' and direction = 'inbound' then 'bot_sending_inbound'
        else 'other_pattern'
    end as duplicate_confidence
from {{ ref('messages_transformed') }}
where length(message_content) > 1000
   or length(message_content) = 0
   or (message_content like '%test%' or message_content like '%TEST%')
   or (user_id like '%bot%' and direction = 'inbound')
