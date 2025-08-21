import time
import yaml as yml
import os
import logging as lg
import datetime as dt
import threading as th
import libs
import libs.fileIO
import libs.lib_ip
import libs.tencent_dns


class Main:
    def __init__(self):
        
        self.CONFIG_FILES=[
            'basic.yml',
            'v6ddns.yml'
        ]
        
        self.CONFIG={}

        
        #日志初始化
        self.logger_init()
        self.logger.info('logger initialization completed.')
        
        self.ctrl={
            'v6ddns': {
                'status': False,
                'ipv6_current': None,
                'thread': th.Thread(target=self.v6ddns_loop),
                'config': None
            }
        }

        #配置文件初始化
        self.configs_init()
        self.logger.info('config files initalization completed')
        
        for i in self.ctrl:
            self.ctrl[i]['thread'].start()


        
    
    def logger_init(self):
        self.logger = lg.getLogger(__name__)
        try:  # 创建日志目录
            os.makedirs("./log")
        except:
            pass
        
        # 清除已存在的处理器，避免重复日志
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # 日志基础设置
        lg.basicConfig(
            filename="./log/" + str(dt.datetime.today().strftime("%Y-%m-%d")) + ".log",
            format="[%(asctime)s][%(levelname)s][%(name)s][%(funcName)s]%(message)s",
            level=lg.INFO,
            encoding="utf-8",
        )
        
        # 添加控制台输出
        console_handler = lg.StreamHandler()
        console_handler.setLevel(lg.INFO)
        formatter = lg.Formatter("[%(asctime)s][%(levelname)s][%(name)s][%(funcName)s]%(message)s")
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        self.logger.info("Started")
    
    def configs_init(self):
        
        #判定模板是否存在
        if not os.path.exists('./templates'):
            self.logger.error('Templates directory does not exist. Please ensure it is present.')
            raise FileNotFoundError("Templates directory does not exist. Please ensure it is present.")

        #判定配置文件夹是否存在
        if not os.path.exists('./config'):
            os.makedirs('./config')
        
        broken=False

        #为每个不存在的配置添加文件
        for config_file in self.CONFIG_FILES:
            if not os.path.exists(f'./config/{config_file}'):
                with open(f'./config/{config_file}', 'w+',encoding='utf-8') as f:
                    with open(f'./templates/{config_file}', 'r',encoding='utf-8') as template:
                        content = template.read()
                        f.write(content)
                
                self.logger.info(f"Created config file: {config_file}")
                broken =True
        
        if broken:
            self.logger.error("Please fill in the configurations in the config file, and restart the script.")
            exit()
        
        for configFileName in self.CONFIG_FILES:
            with open(f'./config/{configFileName}', 'r',encoding='utf-8') as f:
                self.CONFIG.update({
                    configFileName: yml.safe_load(f.read())
                })
                        
    def v6ddns_loop(self):
        """
        IPv6动态DNS更新循环函数
        
        该函数持续监控本地IPv6地址变化，当检测到地址变更时执行相应的处理逻辑。
        函数会不断循环检查当前IPv6地址与记录的地址是否一致，如果不一致则进行更新操作。
        
        参数:
            self: 类实例对象，包含控制信息和日志记录器
            
        返回值:
            无返回值
            
        异常:
            无显式异常处理
        """
        
        if not self.CONFIG['v6ddns.yml']['enabled']:
            return 0
        
        
        # 设置v6ddns状态为运行中
        self.ctrl['v6ddns']['status'] = True
        
        # 记录循环开始日志和当前IPv6地址
        self.logger.info("Starting v6ddns loop")

        
        # 初始记录
        
        saved_v6=libs.lib_ip.get_current_ipv6()
        self.ctrl['v6ddns']['ipv6_current']=saved_v6
        self.logger.info("Current IPv6: %s" % self.ctrl['v6ddns']['ipv6_current'])
        
        if not saved_v6:
            self.logger.error("Failed to get current IPv6 address")
        
        
        while saved_v6:
            time.sleep(int(self.CONFIG['basic.yml']['updateInterval']))
            self.logger.debug("Current IPv6: "+saved_v6+"\t checked")
            
            current_v6 = libs.lib_ip.get_current_ipv6()
            
            if current_v6!=saved_v6:
                
                self.v6ddns_update(current_v6)
                saved_v6 = current_v6
            
            if 1:
                self.v6ddns_update(current_v6)
                saved_v6 = current_v6
            
            break
            

        
        self.logger.info("v6 ddns loop stopped")
        

    def v6ddns_update(self,now):
        self.logger.info('IPv6 Changed.')
        self.logger.info(self.ctrl['v6ddns']['ipv6_current']+' -> '+now)
        
        try:
            records=libs.tencent_dns.query_records(
                self.CONFIG['basic.yml']['secretId'],
                self.CONFIG['basic.yml']['secretKey'],
                self.CONFIG['v6ddns.yml']['rootDomain']
            )
        except Exception as e:
            self.logger.fatal(e)
            return 0
        
        libs.fileIO.writeToJson('tmp.json',records)
            
app=Main()
