from django import template

register = template.Library()

@register.filter
def sum_full_marks(result_list):
    return sum(r.timetable_detail.full_mark for r in result_list if r.timetable_detail)

@register.filter
def sum_pass_marks(result_list):
    return sum(r.timetable_detail.pass_mark for r in result_list if r.timetable_detail)

@register.filter
def sum_obtain_marks(result_list):
    return sum(r.obtain_mark for r in result_list)

@register.filter
def calc_percentage(result_list):
    total_full = sum(r.timetable_detail.full_mark for r in result_list if r.timetable_detail)
    total_obtain = sum(r.obtain_mark for r in result_list)
    if total_full > 0:
        return round((total_obtain / total_full) * 100, 1)
    return 0