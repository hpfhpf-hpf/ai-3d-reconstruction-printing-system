STYLE_SHEET = """
QWidget {
    font-family: '微软雅黑';
}
QGridLayout{
    padding: 0;
}
QGroupBox {
    padding: 10px 3px;
    border: 2px solid #508a88; 
    border-radius: 5px;
    font-family: '微软雅黑'; 
    font: bold 16px;
}
.show{
     background-color: #d3d7d4;
}
QTabWidget::pane {
    border: none;
    background: #f5faff;
}
QProgressBar {
    border: 2px solid #4a90e2; 
    border-radius: 11px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #78cdd1;
    margin: 1px;
    border-radius: 10px;
}

QPushButton {
    background: #4a90e2;
    color: white;
    border: none;
    padding: 5px 10px;
    border-radius: 6px;
}

QPushButton:hover {
    background: #6ca6f4;
}

QPushButton:pressed {
    background: #357abd;
}

QPushButton:disabled {
    background-color: #cccccc; 
    color: #666666;        
}

QListWidget {
    background: white;
    border: 1px solid #dde5ed;
    border-radius: 8px;
    padding: 8px;
}
QListWidget::Item {
  border: 0px;
  background-color: rgba(252,252,252,1);
  padding-top:7px;
  padding-bottom:7px;
}
QListWidget::item:selected {
  background-color: #3366ff;
}

QTextEdit, QTextBrowser {
    background: white;
    border: 1px solid #dde5ed;
    font-weight: 500;
    border-radius: 8px;
    padding: 8px;
    font-family: '宋体';
}
QLineEdit {
    border: 2px solid #dde5ed;
    border-radius: 6px;
    padding: 8px;
}

QLabel {
    color: #2c3e50;
    font-weight: 500;
}

QGroupBox:disabled QLabel{
    color: #2c3e50;
    font-weight: 500;
}

ImagePreview {
    border: 2px solid #e0f0ff;
    border-radius: 12px;
    background: white;
}

.green-button {
    background-color: #4CAF50;
    padding: 15px 30px;
    font-size: 16px;
    border-radius: 6px;
}
.green-button:hover {
    background-color: #45a049;
}
.green-button:pressed {
    background-color: #3e8e41;
}

.red-button {
    background-color: #F44336;
    padding: 10px 20px;
    font-size: 16px;
    border-radius: 6px;
 }
.red-button:hover {
     background-color: #D32F2F;
 }
.red-button:pressed {
     background-color: #C62828;
 }
 .current-process{
    border-radius: 6px;
    background-color: #d3d7d4;
    font-size: 12pt; 
    font-weight: 500;
    padding: 15px 15px;
    color: #494e8f;
 }

"""
