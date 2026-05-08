"""
测试报告生成模块
负责生成可视化的测试报告
"""

import json
import matplotlib.pyplot as plt
from jinja2 import Template
from datetime import datetime
import os
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class ReportGenerator:
    """测试报告生成器类"""
    
    def __init__(self, test_results: Dict[str, Any]):
        """
        初始化报告生成器
        
        Args:
            test_results: 测试结果字典
        """
        self.results = test_results
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.report_dir = "reports"
        self._create_report_dir()
        
        logger.info("ReportGenerator initialized successfully")
    
    def _create_report_dir(self):
        """创建报告目录"""
        if not os.path.exists(self.report_dir):
            os.makedirs(self.report_dir)
            logger.info(f"Report directory created: {self.report_dir}")
    
    def generate_html(self, output_path: str = "report.html") -> str:
        """
        生成HTML格式测试报告
        
        Args:
            output_path: 报告输出路径
            
        Returns:
            生成的报告文件路径
        """
        try:
            logger.info(f"Generating HTML report: {output_path}")
            
            # 准备图表数据
            charts_data = self._prepare_charts_data()
            
            # 渲染HTML模板
            template = Template(self._get_html_template())
            html_content = template.render(
                timestamp=self.timestamp,
                results=self.results,
                charts=charts_data,
                anomaly_types=self._get_anomaly_types(),
                performance_stats=self._calculate_performance_stats(),
                len=len
            )
            
            # 保存HTML文件
            if not os.path.isabs(output_path):
                output_path = os.path.join(self.report_dir, output_path)
            
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(html_content)
            
            logger.info(f"HTML report saved to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Failed to generate HTML report: {e}", exc_info=True)
            return ""
    
    def generate_json(self, output_path: str = "report.json") -> str:
        """
        生成JSON格式测试数据
        
        Args:
            output_path: JSON文件输出路径
            
        Returns:
            生成的JSON文件路径
        """
        try:
            logger.info(f"Generating JSON report: {output_path}")
            
            # 准备JSON数据
            json_data = self._prepare_json_data()
            
            # 保存JSON文件
            if not os.path.isabs(output_path):
                output_path = os.path.join(self.report_dir, output_path)
            
            json_data = self._convert_to_json_serializable(json_data)

            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(json_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"JSON report saved to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Failed to generate JSON report: {e}", exc_info=True)
            return ""
    
    def generate_pdf(self, output_path: str = "report.pdf") -> str:
        """
        生成PDF格式测试报告
        
        Args:
            output_path: PDF文件输出路径
            
        Returns:
            生成的PDF文件路径
        """
        try:
            logger.info(f"Generating PDF report: {output_path}")
            
            # 首先生成HTML报告
            html_path = self.generate_html("temp_report.html")
            if not html_path:
                logger.error("Failed to generate HTML report for PDF conversion")
                return ""
            
            # 使用wkhtmltopdf转换为PDF
            try:
                import pdfkit
                
                pdf_options = {
                    'page-size': 'Letter',
                    'margin-top': '0.75in',
                    'margin-right': '0.75in',
                    'margin-bottom': '0.75in',
                    'margin-left': '0.75in',
                    'encoding': "UTF-8",
                    'no-outline': None,
                    'quiet': ''
                }
                
                if not os.path.isabs(output_path):
                    output_path = os.path.join(self.report_dir, output_path)
                
                pdfkit.from_file(html_path, output_path, options=pdf_options)
                logger.info(f"PDF report saved to: {output_path}")
                
                # 清理临时HTML文件
                os.remove(html_path)
                
                return output_path
                
            except ImportError:
                logger.warning("pdfkit not available, cannot generate PDF report")
                return ""
            except Exception as e:
                logger.error(f"Failed to convert HTML to PDF: {e}")
                return ""
                
        except Exception as e:
            logger.error(f"Failed to generate PDF report: {e}", exc_info=True)
            return ""
    
    def _get_html_template(self) -> str:
        """
        获取HTML报告模板
        
        Returns:
            HTML模板字符串
        """
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>OpenClaw AI Test Report</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        body {
            background-color: #f5f7fa;
            color: #333;
            line-height: 1.6;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            background-color: #2c3e50;
            color: white;
            padding: 30px;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .header p {
            font-size: 1.1em;
            opacity: 0.9;
        }
        
        .metrics {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        
        .metric-card {
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            text-align: center;
        }
        
        .metric-card h3 {
            color: #3498db;
            font-size: 1.2em;
            margin-bottom: 10px;
        }
        
        .metric-value {
            font-size: 2em;
            font-weight: bold;
            color: #2c3e50;
        }
        
        .chart-container {
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin: 20px 0;
        }
        
        .chart-container h2 {
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 1.5em;
        }
        
        .chart-image {
            max-width: 100%;
            height: auto;
            border-radius: 4px;
        }
        
        .anomaly-list {
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin: 20px 0;
        }
        
        .anomaly-list h2 {
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 1.5em;
        }
        
        .anomaly-item {
            background-color: #fef5f5;
            padding: 15px;
            margin-bottom: 10px;
            border-left: 4px solid #e74c3c;
            border-radius: 4px;
        }
        
        .anomaly-item .step {
            font-weight: bold;
            color: #e74c3c;
            margin-bottom: 5px;
        }
        
        .anomaly-item .type {
            font-style: italic;
            margin-bottom: 5px;
        }
        
        .anomaly-details {
            font-size: 0.9em;
            color: #666;
        }
        
        .anomaly-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .anomaly-stat-card {
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 4px;
            text-align: center;
        }
        
        .anomaly-stat-card .count {
            font-size: 1.8em;
            font-weight: bold;
            margin-bottom: 5px;
        }
        
        .collision_anomaly { color: #e74c3c; }
        .memory_leak { color: #f39c12; }
        .performance_issue { color: #e67e22; }
        .error { color: #c0392b; }
        .game_frozen { color: #9b59b6; }
        .unknown { color: #95a5a6; }
        
        .footer {
            text-align: center;
            margin-top: 30px;
            padding: 20px;
            background-color: #2c3e50;
            color: white;
            border-radius: 8px;
        }
        
        .footer p {
            opacity: 0.8;
        }
        
        .screenshot {
            max-width: 300px;
            margin: 10px 0;
            border-radius: 4px;
            border: 1px solid #ddd;
        }
        
        .performance-table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        
        .performance-table th,
        .performance-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        
        .performance-table th {
            background-color: #3498db;
            color: white;
        }
        
        .performance-table tr:hover {
            background-color: #f5f7fa;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>OpenClaw AI Automation Test Report</h1>
            <p>Generated on: {{ timestamp }}</p>
            <p>Level Tested: {{ results.level if 'level' in results else 'N/A' }}</p>
        </div>
        
        <div class="metrics">
            <div class="metric-card">
                <h3>Total Steps</h3>
                <div class="metric-value">{{ results.total_steps if 'total_steps' in results else '0' }}</div>
            </div>
            <div class="metric-card">
                <h3>Anomalies Detected</h3>
                <div class="metric-value">{{ len(results.anomalies) if 'anomalies' in results and results.anomalies else '0' }}</div>
            </div>
            <div class="metric-card">
                <h3>Average FPS</h3>
                <div class="metric-value">{{ "{:.2f}".format(results.performance.avg_fps if 'performance' in results and 'avg_fps' in results.performance else 0) }}</div>
            </div>
            <div class="metric-card">
                <h3>Test Duration</h3>
                <div class="metric-value">{{ "{:.2f}s".format(results.performance.total_time if 'performance' in results and 'total_time' in results.performance else 0) }}</div>
            </div>
        </div>
        
        {% if charts and charts.memory_plot %}
        <div class="chart-container">
            <h2>Memory Usage Trend</h2>
            <img src="{{ charts.memory_plot }}" alt="Memory Usage" class="chart-image">
        </div>
        {% endif %}
        
        {% if charts and charts.fps_plot %}
        <div class="chart-container">
            <h2>FPS Performance Over Time</h2>
            <img src="{{ charts.fps_plot }}" alt="FPS Performance" class="chart-image">
        </div>
        {% endif %}
        
        {% if anomaly_types %}
        <div class="chart-container">
            <h2>Anomaly Distribution</h2>
            <div class="anomaly-stats">
                {% for type, count in anomaly_types.items() %}
                <div class="anomaly-stat-card">
                    <div class="count {{ type }}">{{ count }}</div>
                    <div class="type">{{ type.replace('_', ' ').title() }}</div>
                </div>
                {% endfor %}
            </div>
        </div>
        {% endif %}
        
        {% if 'anomalies' in results and results.anomalies %}
        <div class="anomaly-list">
            <h2>Anomaly Details</h2>
            {% for anomaly in results.anomalies %}
            <div class="anomaly-item">
                <div class="step">Step: {{ anomaly.step }}</div>
                <div class="type {{ anomaly.type }}">Type: {{ anomaly.type.replace('_', ' ').title() }}</div>
                {% if anomaly.screenshot %}
                <img src="{{ anomaly.screenshot }}" alt="Anomaly Screenshot" class="screenshot">
                {% endif %}
                <div class="anomaly-details">
                    {% if 'details' in anomaly %}
                        {% for key, value in anomaly.details.items() %}
                        <p><strong>{{ key }}:</strong> {{ value }}</p>
                        {% endfor %}
                    {% endif %}
                </div>
            </div>
            {% endfor %}
        </div>
        {% else %}
        <div class="chart-container">
            <h2>No Anomalies Detected</h2>
            <p>The test completed successfully without any detected anomalies.</p>
        </div>
        {% endif %}
        
        {% if performance_stats %}
        <div class="chart-container">
            <h2>Performance Statistics</h2>
            <table class="performance-table">
                <tr>
                    <th>Metric</th>
                    <th>Value</th>
                    <th>Status</th>
                </tr>
                {% for stat in performance_stats %}
                <tr>
                    <td>{{ stat.name }}</td>
                    <td>{{ stat.value }}</td>
                    <td>{{ stat.status }}</td>
                </tr>
                {% endfor %}
            </table>
        </div>
        {% endif %}
        
        <div class="footer">
            <p>OpenClaw AI Automation Test Tool - Generated by AI Test System</p>
            <p>Report generated on {{ timestamp }}</p>
        </div>
    </div>
</body>
</html>
        """
    
    def _prepare_charts_data(self) -> Dict[str, str]:
        """
        准备图表数据
        
        Returns:
            图表数据字典
        """
        charts = {}
        
        try:
            # 生成内存使用趋势图
            if 'test_log' in self.results and self.results['test_log']:
                memory_plot = self._generate_memory_usage_plot()
                if memory_plot:
                    charts['memory_plot'] = memory_plot
            
            # 生成FPS趋势图
            if 'test_log' in self.results and self.results['test_log']:
                fps_plot = self._generate_fps_plot()
                if fps_plot:
                    charts['fps_plot'] = fps_plot
            
        except Exception as e:
            logger.error(f"Failed to prepare charts data: {e}")
        
        return charts
    
    def _generate_memory_usage_plot(self) -> str:
        """
        生成内存使用趋势图
        
        Returns:
            图表文件路径
        """
        try:
            steps = []
            memory_usage = []
            
            for log_entry in self.results['test_log']:
                if log_entry['step'] % 100 == 0:  # 每100步采样一次
                    steps.append(log_entry['step'])
                    memory_mb = log_entry['memory_usage'] / (1024 * 1024)
                    memory_usage.append(memory_mb)
            
            if not steps or not memory_usage:
                return ""
            
            plt.figure(figsize=(12, 6))
            plt.plot(steps, memory_usage, label='Memory Usage', color='#3498db', linewidth=2)
            plt.axhline(y=512, color='#e74c3c', linestyle='--', label='512MB Threshold')
            plt.title('Memory Usage During Test')
            plt.xlabel('Step')
            plt.ylabel('Memory (MB)')
            plt.legend()
            plt.grid(True, alpha=0.3)
            
            plot_path = os.path.join(self.report_dir, 'memory_usage.png')
            plt.savefig(plot_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return plot_path
            
        except Exception as e:
            logger.error(f"Failed to generate memory usage plot: {e}")
            return ""
    
    def _generate_fps_plot(self) -> str:
        """
        生成FPS趋势图
        
        Returns:
            图表文件路径
        """
        try:
            steps = []
            fps_values = []
            
            for log_entry in self.results['test_log']:
                if log_entry['step'] % 100 == 0:  # 每100步采样一次
                    steps.append(log_entry['step'])
                    fps_values.append(log_entry['fps'])
            
            if not steps or not fps_values:
                return ""
            
            plt.figure(figsize=(12, 6))
            plt.plot(steps, fps_values, label='FPS', color='#2ecc71', linewidth=2)
            plt.axhline(y=30, color='#f39c12', linestyle='--', label='30 FPS Minimum')
            plt.axhline(y=60, color='#27ae60', linestyle='--', label='60 FPS Target')
            plt.title('Frames Per Second (FPS) During Test')
            plt.xlabel('Step')
            plt.ylabel('FPS')
            plt.legend()
            plt.grid(True, alpha=0.3)
            
            plot_path = os.path.join(self.report_dir, 'fps_plot.png')
            plt.savefig(plot_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return plot_path
            
        except Exception as e:
            logger.error(f"Failed to generate FPS plot: {e}")
            return ""
    
    def _get_anomaly_types(self) -> Dict[str, int]:
        """
        获取异常类型统计
        
        Returns:
            异常类型字典，包含类型和数量
        """
        if 'anomalies' not in self.results or not self.results['anomalies']:
            return {}
        
        anomaly_types = {}
        for anomaly in self.results['anomalies']:
            anomaly_type = anomaly.get('type', 'unknown')
            if anomaly_type in anomaly_types:
                anomaly_types[anomaly_type] += 1
            else:
                anomaly_types[anomaly_type] = 1
        
        return anomaly_types
    
    def _calculate_performance_stats(self) -> list:
        """
        计算性能统计信息
        
        Returns:
            性能统计列表
        """
        stats = []
        
        if 'performance' in self.results:
            perf = self.results['performance']
            
            # FPS统计
            avg_fps = perf.get('avg_fps', 0)
            if avg_fps >= 60:
                fps_status = 'Excellent'
            elif avg_fps >= 30:
                fps_status = 'Good'
            else:
                fps_status = 'Poor'
            
            stats.append({
                'name': 'Average FPS',
                'value': f"{avg_fps:.2f}",
                'status': fps_status
            })
            
            # 内存统计
            avg_memory = perf.get('avg_memory', 0) / (1024 * 1024)
            if avg_memory < 256:
                memory_status = 'Excellent'
            elif avg_memory < 512:
                memory_status = 'Good'
            else:
                memory_status = 'Poor'
            
            stats.append({
                'name': 'Average Memory Usage',
                'value': f"{avg_memory:.2f} MB",
                'status': memory_status
            })
            
            # 总时间
            total_time = perf.get('total_time', 0)
            stats.append({
                'name': 'Total Test Time',
                'value': f"{total_time:.2f} seconds",
                'status': 'N/A'
            })
            
            # 步数每秒
            steps_per_second = perf.get('steps_per_second', 0)
            stats.append({
                'name': 'Steps Per Second',
                'value': f"{steps_per_second:.2f}",
                'status': 'N/A'
            })
        
        return stats
    
    def _prepare_json_data(self) -> Dict[str, Any]:
        """
        准备JSON格式的测试数据
        
        Returns:
            JSON数据字典
        """
        json_data = {
            'metadata': {
                'timestamp': self.timestamp,
                'version': '1.0.0',
                'generator': 'OpenClaw AI Test Tool'
            },
            'summary': {
                'total_steps': self.results.get('total_steps', 0),
                'anomalies_count': len(self.results.get('anomalies', [])),
                'level': self.results.get('level', 'N/A')
            },
            'performance': self.results.get('performance', {}),
            'anomalies': self.results.get('anomalies', []),
            'anomaly_types': self._get_anomaly_types()
        }
        
        return json_data

    @staticmethod
    def _convert_to_json_serializable(obj):
        """递归转换numpy类型为Python原生类型，确保JSON可序列化"""
        import numpy as np
        if isinstance(obj, dict):
            return {k: ReportGenerator._convert_to_json_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return [ReportGenerator._convert_to_json_serializable(item) for item in obj]
        elif isinstance(obj, (np.integer,)):
            return int(obj)
        elif isinstance(obj, (np.floating,)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.bool_):
            return bool(obj)
        return obj
