from flask import Flask, render_template, request, jsonify
import math

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')  # 会自动查找templates文件夹

# C型材计算
@app.route('/calculate/cshape', methods=['POST'])
def calc_cshape():
    try:
        data = request.json
        h, b, c, t, l, num = data['h'], data['b'], data['c'], data['t'], data['l'], data['num']
        # 单位重量公式: 8143 * ((h + 2*b + 2*c - 8*t) * t) * 10^-6
        unit_weight = 8143 * ((h + 2*b + 2*c - 8*t) * t) * 1e-6
        single_weight = l * unit_weight
        total_weight = single_weight * num
        return jsonify({
            'success': True, 
            'unitWeight': round(unit_weight, 3),    #每米重量，保留3位小数
            'singleWeight': round(single_weight, 3),    #单根重量，保留3位小数
            'totalWeight': round(total_weight, 3),     #总重量，保留3位小数
            'totalCost': round(total_weight * 5, 2)     #总成本（按5元/kg）
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# L型材计算
@app.route('/calculate/lshape', methods=['POST'])
def calc_lshape():
    try:
        data = request.json
        long, short, t, length, num = data['long'], data['short'], data['t'], data['len'], data['num']
        unit_weight = 7930 * ((t * (long + short - t) + 10.75) / 1e6)
        single_weight = length * unit_weight
        total_weight = single_weight * num
        return jsonify({
            'success': True, 
            'unitWeight': round(unit_weight, 3), 
            'singleWeight': round(single_weight, 3), 
            'totalWeight': round(total_weight, 3), 
            'totalCost': round(total_weight * 5, 2)
            })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# 矩形管计算
@app.route('/calculate/rect', methods=['POST'])
def calc_rect():
    try:
        data = request.json
        a, b, t, length, num = data['a'], data['b'], data['t'], data['len'], data['num']
        single_weight = 5620 * ((a * b - (a - 2*t) * (b - 2*t)) / 1e6) * length / 1000
        total_weight = single_weight * num
        return jsonify({
            'success': True, 
            'singleWeight': round(single_weight, 3), 
            'totalWeight': round(total_weight, 3), 
            'totalCost': round(total_weight * 5, 2)
            })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# 抱箍计算
@app.route('/calculate/baogu', methods=['POST'])
def calc_baogu():
    try:
        data = request.json
        l, w, t, r, num = data['l'], data['w'], data['t'], data['r'], data['num']
        unit_weight = 7850 * ((l - r + math.pi * r / 2) * w * t / 1e9)
        total_weight = unit_weight * num
        return jsonify({
            'success': True, 
            'unitWeight': round(unit_weight, 3),
              'totalWeight': round(total_weight, 3), 
              'totalCost': round(total_weight * 5, 2)
              })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# 拉条计算
@app.route('/calculate/latiao', methods=['POST'])
def calc_latiao():
    try:
        data = request.json
        d, length, num = data['d'], data['len'], data['num']
        area = math.pi * (d/2)**2 / 1000000
        total_weight = 7850 * area * length * num
        return jsonify({
            'success': True, 
            'totalWeight': round(total_weight, 3), 
            'totalCost': round(total_weight * 5, 2)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# 撑杆计算
@app.route('/calculate/chenggang', methods=['POST'])
def calc_chenggang():
    try:
        data = request.json
        d, t, length, num = data['d'], data['t'], data['len'], data['num']
        area = math.pi * t * (d - t) / 1000000
        total_weight = 7850 * area * length * num
        return jsonify({
            'success': True, 
            'totalWeight': round(total_weight, 3), 
            'totalCost': round(total_weight * 5, 2)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# 批量计算接口
@app.route('/batch/<type>', methods=['POST'])
def batch_calc(type):
    try:
        items = request.json['items']
        results = []
        total_weight_sum = 0
        
        for item in items:
            # 根据类型调用对应的计算函数
            if type == 'cshape':
                unit_weight = 8143 * ((item['h'] + 2*item['b'] + 2*item['c'] - 8*item['t']) * item['t']) * 1e-6
                total = item['l'] * unit_weight * item['num']
            elif type == 'lshape':
                unit_weight = 7930 * ((item['t'] * (item['long'] + item['short'] - item['t']) + 10.75) / 1e6)
                total = item['len'] * unit_weight * item['num']
            elif type == 'rect':
                total = 5620 * ((item['a'] * item['b'] - (item['a'] - 2*item['t']) * (item['b'] - 2*item['t'])) / 1e6) * item['len'] / 1000 * item['num']
            elif type == 'baogu':
                unit_weight = 7850 * ((item['l'] - item['r'] + math.pi * item['r'] / 2) * item['w'] * item['t'] / 1e9)
                total = unit_weight * item['num']
            elif type == 'latiao':
                area = math.pi * (item['d']/2)**2 / 1000000
                total = 7850 * area * item['len'] * item['num']
            elif type == 'chenggang':
                area = math.pi * item['t'] * (item['d'] - item['t']) / 1000000
                total = 7850 * area * item['len'] * item['num']
            else:
                total = 0
            
            total_weight_sum += total
            results.append({
                'totalWeight': round(total, 2),
                'totalCost': round(total * 5, 2)
            })
        
        return jsonify({
            'success': True, 
            'results': results, 
            'grandTotal': round(total_weight_sum, 2), 
            'grandCost': round(total_weight_sum * 5, 2)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    
if __name__ == '__main__':
    print("=" * 60)
    print("🏗️ 钢材计算器启动成功！")
    print("📐 支持: C型材 | L型材 | 矩形管 | 抱箍 | 拉条 | 撑杆")
    print("🌐 请在浏览器打开: http://localhost:5000")
    print("⏹️  按 Ctrl+C 停止服务")
    print("=" * 60)
    app.run(debug=True, port=5000)