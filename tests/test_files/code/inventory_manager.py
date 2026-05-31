def calculate_inventory(beans_kg, daily_usage):
    # 计算剩余咖啡豆支撑天数
    return beans_kg / daily_usage

print(f'Remaining days: {calculate_inventory(10, 0.5)}')
