import pandas as pd


def load_data(file_path):
    """
    根据文件类型加载数据，支持CSV和Excel格式。
    """
    if file_path.endswith('.csv'):
        data = pd.read_csv(file_path)
    elif file_path.endswith('.xlsx'):
        data = pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format. Please provide a CSV or Excel file.")

    return data

def analyze_conflict(data):
    """
    解析三元组并构建冲突模型，生成冲突主体和应对策略。

    """
    conflicts = []
    for index, row in data.iterrows():
        subject_A = row['主体A']
        subject_B = row['主体B']
        relation = row['关系C']

        # 简单示例：假设冲突模型根据关系生成
        if relation == '对抗':
            strategy_A = f'{subject_A} 应采取攻势策略'
            strategy_B = f'{subject_B} 应采取防御策略'
        elif relation == '合作':
            strategy_A = f'{subject_A} 应采取合作策略'
            strategy_B = f'{subject_B} 应采取合作策略'
        else:
            strategy_A = f'{subject_A} 应采取中立策略'
            strategy_B = f'{subject_B} 应采取中立策略'

        conflicts.append({
            '主体A': subject_A,
            '主体B': subject_B,
            '关系': relation,
            '主体A策略': strategy_A,
            '主体B策略': strategy_B
        })

    return pd.DataFrame(conflicts)


def save_results(conflict_df, output_path):
    """
    保存冲突分析结果为CSV文件。
    """
    conflict_df.to_csv(output_path, index=False)
    print(f"结果已保存至 {output_path}")


if __name__ == "__main__":
    # 输入文件路径
    input_file = 'input_file.csv'  # 或者 'input_file.xlsx'
    output_file = 'conflict_analysis_output.csv'

    # 读取数据
    data = load_data(input_file)

    # 分析冲突并生成策略
    conflict_analysis = analyze_conflict(data)

    # 保存结果
    save_results(conflict_analysis, output_file)
