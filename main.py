import cv2
import math

from control import screenshot, double_click
from solver import BullpenSolver

def sort_contours(contours):
    boxes = [cv2.boundingRect(c) for c in contours]  # x, y, w, h
    pairs = list(zip(contours, boxes))

    # 先按顶部 y 坐标粗略排序
    pairs.sort(key=lambda p: p[1][1])

    # 分组：重叠在同一行的放一起
    rows = []
    current_row = []
    last_bottom = -1

    for cnt, box in pairs:
        x, y, w, h = box
        top = y
        bottom = y + h

        if not current_row:
            current_row.append((cnt, box))
            last_bottom = bottom
        else:
            # 如果当前顶部 < 上一行底部 → 说明重叠，属于同一行
            if top < last_bottom - 5:  # -5 容错
                current_row.append((cnt, box))
                last_bottom = max(last_bottom, bottom)
            else:
                # 新行
                rows.append(current_row)
                current_row = [(cnt, box)]
                last_bottom = bottom

    if current_row:
        rows.append(current_row)

    # 每一行内部按 x 从左到右排序
    sorted_pairs = []
    for row in rows:
        row_sorted = sorted(row, key=lambda p: p[1][0])  # 按x排序
        sorted_pairs.extend(row_sorted)

    sorted_contours = [c for c, _ in sorted_pairs]
    sorted_boxes = [b for _, b in sorted_pairs]

    return sorted_contours, sorted_boxes

def deal(img):
    contours, _ = cv2.findContours(cv2.Canny(img, 100, 200), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    contours, _ = sort_contours(contours)

    color = []
    color_set = {}
    
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w < 50 or h < 50:  # 过滤掉过小的轮廓
            continue
        cx, cy = x + w // 2, y + h // 2
        b, g, r = img[cy, cx]
        hex_color = f"#{r:02x}{g:02x}{b:02x}"
        
        if hex_color not in color_set:
            color_set[hex_color] = len(color_set)

        color.append(color_set[hex_color])
    
    print(len(contours), len(color))
    
    # for i, contour in enumerate(contours):
    #     x, y, w, h = cv2.boundingRect(contour)
    #     if w > 100 and h > 100:
    #         cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
    #         cv2.putText(img, str(color[i]), (x + 20, y + 50), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    # cv2.imwrite("result.png", img)
    
    n = int(math.sqrt(len(color)))
    
    color_square = []
    for i in range(n):
        row = color[i*n:(i+1)*n]
        color_square.append(row)

    return contours, color_square

def coord(cows, contours):
    screen_positions = []
    
    # 先过滤出有效轮廓（和你deal函数里一样过滤大小）
    valid_contours = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if w > 50 and h > 50:  # 必须和deal函数里的阈值一致
            valid_contours.append(cnt)
    
    # 把每个 (row, col) 转成屏幕坐标
    n = int(len(valid_contours) ** 0.5)  # 正方形边长
    for (row, col) in cows:
        idx = row * n + col  # 一维索引
        if idx >= len(valid_contours):
            continue
        
        # 获取对应边框
        x, y, w, h = cv2.boundingRect(valid_contours[idx])
        cx = x + w // 2
        cy = y + h // 2
        
        # 存入：左上角(x,y) + 中心点(cx,cy)
        screen_positions.append((cx, cy + 800))
    
    return screen_positions
    
if __name__ == "__main__":
    # img = cv2.imread("screen.png")[800:2050]
    
    screenshot()
    img = cv2.imread("screen.png")[800:2050]
    
    contours, color = deal(img)
    
    print(color)
    
    solver = BullpenSolver(color)
    result, cows = solver.solve()
    print("YES" if result else "NO")
    print(cows)  # 输出奶牛位置
    
    positions = coord(cows, contours)
    print(positions)  # 输出屏幕坐标
    
    for x, y in positions:
        double_click(x, y)