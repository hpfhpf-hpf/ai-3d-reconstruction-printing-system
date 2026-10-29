from email.mime.text import MIMEText  # 专门发送正文
from email.mime.multipart import MIMEMultipart  # 发送多个部分
from email.mime.application import MIMEApplication  # 发送附件
import smtplib  # 发送邮件
import re


def is_qq_email(email):
    # 定义 QQ 邮箱的正则表达式模式
    pattern = r'^[1-9]\d{4,10}@qq\.com$'
    # 使用 re.match 函数进行匹配
    if re.match(pattern, email):
        return True
    return False


class EmailBody:
    _instance = None

    def __init__(self):
        # 构造一个邮件体：正文 附件
        self.__send_user = '2173750027@qq.com'  # 发件人
        self.__password = 'sttihzkovbocdidj'  # 授权码/密码
        self.__port = 587
        self.__server_address = 'smtp.qq.com'  # 服务器地址
        self.__mail_type = '1'  # 邮件类型

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def send_email(self, receive_users, file):
        msg = MIMEMultipart()
        msg['Subject'] = 'Scanned model'  # 邮件主题
        msg['From'] = self.__send_user
        msg['To'] = receive_users
        msg.attach(MIMEText('这是扫描出的模型文件, 请查收', 'plain'))  # 把正文加到邮件体里面去
        # 构建邮件附件
        part_attach1 = MIMEApplication(open(file, 'rb').read())  # 打开附件
        part_attach1.add_header('Content-Disposition', 'attachment', filename=file)  # 为附件命名
        msg.attach(part_attach1)  # 添加附件
        # 发送邮件 SMTP
        try:
            smtp = smtplib.SMTP(self.__server_address, self.__port)  # 连接服务器，SMTP_SSL是安全传输
            smtp.starttls()
            smtp.login(self.__send_user, self.__password)
            smtp.sendmail(self.__send_user, receive_users, msg.as_string())  # 发送邮件
            smtp.quit()
        except smtplib.SMTPAuthenticationError:
            raise Exception("邮件发送失败，请检查用户名或密码。")
        except smtplib.SMTPServerDisconnected:
            raise Exception("邮件发送失败，请检查网络连接。")
        return True
