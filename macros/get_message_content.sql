-- Macro to derive unified message content
-- This macro standardizes the logic for determining message content

{% macro get_message_content(direction, content, rendered_content) %}
    case 
        when {{ direction }} = 'inbound' then {{ content }}
        when {{ direction }} = 'outbound' then {{ rendered_content }}
        else {{ content }}
    end
{% endmacro %}
