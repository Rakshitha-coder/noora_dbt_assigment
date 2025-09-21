-- Macro to derive user ID from message direction
-- This macro standardizes the logic for determining user_id

{% macro get_user_id(direction, masked_from_addr, masked_addressee) %}
    case 
        when {{ direction }} = 'inbound' then {{ masked_from_addr }}
        when {{ direction }} = 'outbound' then {{ masked_addressee }}
        else null
    end
{% endmacro %}
