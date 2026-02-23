// 获取DOM元素
const imageInput = document.getElementById('imageInput');
const originalImage = document.getElementById('originalImage');
const resultImage = document.getElementById('resultImage');
const convertBtn = document.getElementById('convertBtn');
const downloadBtn = document.getElementById('downloadBtn');
const beanSize = document.getElementById('beanSize');
const beanSizeValue = document.getElementById('beanSizeValue');
const colorCount = document.getElementById('colorCount');
const colorCountValue = document.getElementById('colorCountValue');
const originalEmptyTip = document.getElementById('originalEmptyTip');
const resultEmptyTip = document.getElementById('resultEmptyTip');

// 更新滑块值显示
beanSize.addEventListener('input', () => {
    beanSizeValue.textContent = beanSize.value;
});

colorCount.addEventListener('input', () => {
    colorCountValue.textContent = colorCount.value;
});

// 预览上传的图片
imageInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = (event) => {
            originalImage.src = event.target.result;
            originalEmptyTip.style.display = 'none'; // 隐藏空提示
            resultImage.src = '';
            resultEmptyTip.style.display = 'block'; // 显示结果空提示
            downloadBtn.style.display = 'none';
        };
        reader.readAsDataURL(file);
    }
});

// 转换图片
convertBtn.addEventListener('click', async () => {
    const file = imageInput.files[0];
    if (!file) {
        // 美化提示框（替代alert）
        const alertDiv = document.createElement('div');
        alertDiv.style.position = 'fixed';
        alertDiv.style.top = '20px';
        alertDiv.style.left = '50%';
        alertDiv.style.transform = 'translateX(-50%)';
        alertDiv.style.padding = '15px 25px';
        alertDiv.style.background = '#f44336';
        alertDiv.style.color = 'white';
        alertDiv.style.borderRadius = '8px';
        alertDiv.style.boxShadow = '0 4px 12px rgba(0,0,0,0.15)';
        alertDiv.style.zIndex = '9999';
        alertDiv.style.transition = 'all 0.3s ease';
        alertDiv.textContent = '请先选择图片！';
        document.body.appendChild(alertDiv);

        // 3秒后移除提示
        setTimeout(() => {
            alertDiv.style.opacity = '0';
            setTimeout(() => document.body.removeChild(alertDiv), 300);
        }, 3000);

        return;
    }

    // 创建FormData
    const formData = new FormData();
    formData.append('image', file);
    formData.append('bean_size', beanSize.value);
    formData.append('color_count', colorCount.value);

    try {
        // 显示加载状态
        convertBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i><span>转换中...</span>';
        convertBtn.disabled = true;

        // 发送转换请求
        const response = await fetch('/convert', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || '转换失败');
        }

        // 显示结果图片
        const blob = await response.blob();
        const imageUrl = URL.createObjectURL(blob);
        resultImage.src = imageUrl;
        resultEmptyTip.style.display = 'none'; // 隐藏结果空提示

        // 设置下载链接
        downloadBtn.href = imageUrl;
        downloadBtn.download = `拼豆图片_${Date.now()}.png`;
        downloadBtn.style.display = 'flex';

    } catch (error) {
        // 错误提示
        const errorDiv = document.createElement('div');
        errorDiv.style.position = 'fixed';
        errorDiv.style.top = '20px';
        errorDiv.style.left = '50%';
        errorDiv.style.transform = 'translateX(-50%)';
        errorDiv.style.padding = '15px 25px';
        errorDiv.style.background = '#f44336';
        errorDiv.style.color = 'white';
        errorDiv.style.borderRadius = '8px';
        errorDiv.style.boxShadow = '0 4px 12px rgba(0,0,0,0.15)';
        errorDiv.style.zIndex = '9999';
        errorDiv.style.transition = 'all 0.3s ease';
        errorDiv.textContent = error.message;
        document.body.appendChild(errorDiv);

        setTimeout(() => {
            errorDiv.style.opacity = '0';
            setTimeout(() => document.body.removeChild(errorDiv), 300);
        }, 3000);

    } finally {
        // 恢复按钮状态
        convertBtn.innerHTML = '<i class="fas fa-magic"></i><span>开始转换</span>';
        convertBtn.disabled = false;
    }
});