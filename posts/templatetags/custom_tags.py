from django import template
register = template.Library()

# Template filter로 등록 -> Template에서 {% load "태그가 포함된 모듈명" %} 형식으로 불러온 뒤 사용 가능
@register.filter
def concat(value, arg):
    return f"{value}{arg}"