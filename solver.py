n = 0
color = []  # 二维列表，存储每格颜色/区域编号
used_col = []  # 标记列是否被使用
used_region = []  # 标记区域是否被使用
cows = []  # 存储奶牛位置（原代码未使用，保留）

def adjacent_to_existing(row: int, col: int) -> bool:
    # 上下左右四个方向
    dirs = [(-1, -1), (-1, 0), (-1, 1),
            (0, -1),          (0, 1),
            (1, -1),  (1, 0), (1, 1)]
    for dr, dc in dirs:
        r = row + dr
        c = col + dc
        if 0 <= r < n and 0 <= c < n:
            # 检查 (r,c) 是否是已经放置奶牛的位置
            if (r, c) in cows:
                return True
    return False

class BullpenSolver:
    def __init__(self, color_grid):
        global n, color, used_col, used_region
        n = len(color_grid)
        color = color_grid
        used_col = [False] * n
        used_region = [False] * (n + 1)

    def dfs(self, row: int) -> bool:
        """深度优先搜索，逐行放置奶牛"""
        # 递归终止条件：所有行都处理完成
        if row == n:
            return True

        # 遍历当前行的所有列
        for col in range(n):
            reg = color[row][col]  # 获取当前格子的区域编号

            # 剪枝条件：列已用 / 区域已用 / 相邻已有奶牛
            if used_col[col]:
                continue
            if used_region[reg]:
                continue
            if adjacent_to_existing(row, col):
                continue

            # 标记使用
            used_col[col] = True
            used_region[reg] = True
            cows.append((row, col))  # 记录奶牛位置

            # 递归处理下一行
            if self.dfs(row + 1):
                return True

            # 回溯：撤销标记
            cows.pop()
            used_col[col] = False
            used_region[reg] = False

        # 当前行没有合法位置，回溯
        return False
    
    def solve(self):
        return self.dfs(0), cows

if __name__ == "__main__":
    color = [
        [1,1,2,3,3,3,4,5,5,5],
        [1,6,2,3,7,3,4,4,8,5],
        [1,6,2,3,7,7,7,4,8,5],
        [1,6,3,3,9,9,7,4,8,5],
        [1,6,3,6,9,7,7,8,8,5],
        [1,6,6,6,9,8,8,8,5,5],
        [1,1,1,1,9,9,9,9,5,0],
        [0,0,0,0,0,0,0,9,5,0],
        [0,5,5,5,5,5,5,5,5,0],
        [0,0,0,0,0,0,0,0,0,0],
    ]
    # used_col = [False] * n
    # used_region = [False] * (n + 1)
    # cows = []

    # result = dfs(0)
    # print("YES" if result else "NO")
    # print(cows)  # 输出奶牛位置
    # 
    solver = BullpenSolver(color)
    result, cows = solver.solve()
    print("YES" if result else "NO")
    print(cows)  # 输出奶牛位置