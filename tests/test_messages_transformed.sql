-- Test to ensure messages_transformed has the expected structure
-- This test verifies that the transformed model has the required fields

select 
    message_uuid,
    user_id,
    direction,
    message_content,
    latest_status
from {{ ref('messages_transformed') }}
where message_uuid is null
   or user_id is null
   or direction is null
   or message_content is null
