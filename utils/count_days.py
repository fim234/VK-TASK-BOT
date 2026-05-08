from datetime import datetime, timedelta

def count_week(date): 
    
    year, month, day = str(date).split('-')
    
    
    year_int = int(year)
    month_int = int(month)
    day_int = int(day)
    
    dates = []
    result = []
    
    
    for i in range(7):
        one_week_before = datetime(year_int, month_int, day_int) - timedelta(days=i)
        dates.append(one_week_before)
    
    
    for j in dates:
        date1, els = str(j).split(' ')
        result.append(date1)
    
    return result




def current_time_formatted():
    date_none_format = datetime.now()
    date, els = str(date_none_format).split(' ')
    return str(date)

print(current_time_formatted()) 

