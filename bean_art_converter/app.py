from flask import Flask, render_template, request, send_file, jsonify
from PIL import Image, ImageDraw
import io
import os
import numpy as np
import cv2  # 提前导入，避免运行时导入问题

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 限制上传大小 16MB
app.config['UPLOAD_FOLDER'] = 'temp'

# 创建临时文件夹
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def convert_to_bean_art(image, bean_size=10, color_count=16, gap_size=1):
    """
    将图片转换为真实拼豆风格（优化版）
    :param image: PIL Image 对象
    :param bean_size: 拼豆颗粒大小（像素，建议10-20）
    :param color_count: 保留的颜色数量
    :param gap_size: 拼豆之间的间隙大小（像素）
    :return: 转换后的 PIL Image 对象
    """
    # 1. 预处理：统一转为RGB，避免透明通道干扰
    img_rgb = image.convert('RGB')
    width, height = img_rgb.size

    # 2. 计算拼豆网格尺寸（考虑间隙）
    # 每个拼豆单元 = 颗粒大小 + 间隙
    unit_size = bean_size + gap_size
    grid_width = (width // unit_size) + 1
    grid_height = (height // unit_size) + 1

    # 3. 缩小图片做色彩量化（保留核心颜色）
    small_img = img_rgb.resize((grid_width, grid_height), Image.Resampling.NEAREST)
    img_array = np.array(small_img)
    pixels = img_array.reshape((-1, 3))
    pixels = np.float32(pixels)

    # K-Means 色彩聚类（优化参数，提升颜色纯净度）
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 200, 0.01)
    _, labels, centers = cv2.kmeans(
        pixels, color_count, None, criteria, 15, cv2.KMEANS_PP_CENTERS  # 用PP初始化，聚类更均匀
    )

    # 应用量化后的颜色
    centers = np.uint8(centers)
    quantized_pixels = centers[labels.flatten()]
    quantized_img = quantized_pixels.reshape(grid_height, grid_width, 3)
    quantized_img = Image.fromarray(quantized_img)

    # 4. 创建拼豆画布（最终尺寸与原图一致）
    result_img = Image.new('RGB', (width, height), color=(255, 255, 255))  # 白色背景模拟拼豆板
    draw = ImageDraw.Draw(result_img)

    # 5. 绘制圆形拼豆颗粒（核心优化）
    for y in range(grid_height):
        for x in range(grid_width):
            # 获取当前拼豆的颜色
            color = quantized_img.getpixel((x, y))
            # 计算拼豆在画布上的位置（居中，留间隙）
            x_pos = x * unit_size + gap_size // 2
            y_pos = y * unit_size + gap_size // 2
            # 绘制圆形（ellipse画圆：x1,y1,x2,y2 为外接矩形）
            circle_bbox = [
                x_pos, y_pos,
                x_pos + bean_size, y_pos + bean_size
            ]
            # 填充圆形（拼豆主体）
            draw.ellipse(circle_bbox, fill=color)
            # 可选：添加拼豆高光（模拟塑料质感）
            highlight_bbox = [
                x_pos + 2, y_pos + 2,
                x_pos + bean_size - 4, y_pos + bean_size - 4
            ]
            highlight_color = (
                min(color[0] + 30, 255),
                min(color[1] + 30, 255),
                min(color[2] + 30, 255)
            )
            draw.ellipse(highlight_bbox, fill=highlight_color)

    # 6. 裁剪到原图尺寸（避免边缘多余空白）
    result_img = result_img.crop((0, 0, width, height))

    return result_img


@app.route('/')
def index():
    """渲染首页"""
    return render_template('index.html')


@app.route('/convert', methods=['POST'])
def convert_image():
    """处理图片转换请求"""
    try:
        # 获取上传的文件和参数
        if 'image' not in request.files:
            return jsonify({'error': '未上传图片'}), 400

        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': '请选择图片文件'}), 400

        # 获取拼豆参数（新增gap_size参数）
        bean_size = int(request.form.get('bean_size', 12))  # 增大默认颗粒尺寸
        color_count = int(request.form.get('color_count', 12))  # 减少默认颜色数，增强对比
        gap_size = int(request.form.get('gap_size', 1))  # 拼豆间隙

        # 打开并处理图片
        img = Image.open(file.stream).convert('RGB')
        result_img = convert_to_bean_art(img, bean_size, color_count, gap_size)

        # 将结果图片保存到内存
        img_io = io.BytesIO()
        result_img.save(img_io, 'PNG', quality=100)
        img_io.seek(0)

        # 返回处理后的图片
        return send_file(img_io, mimetype='image/png')

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)