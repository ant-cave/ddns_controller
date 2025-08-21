# -*- coding: utf-8 -*-
"""
 Tencent Cloud DNS SDK
"""
import json
import logging

# 腾讯云SDK导入
from tencentcloud.common import credential
from tencentcloud.common.credential import Credential
from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.dnspod.v20210323 import dnspod_client, models

# 配置日志格式
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger('DDNS')


def create_record(key, id, domain, sub_domain, record_type, record_line, value):
    """创建新的DNS记录"""
    try:
        cred = credential.Credential(key, id)
        client = dnspod_client.DnspodClient(cred, "ap-guangzhou")
        
        request = models.CreateRecordRequest()
        params = {
            "Domain": domain,
            "SubDomain": sub_domain,
            "RecordType": record_type,
            "RecordLine": record_line,
            "Value": value
        }
        request.from_json_string(json.dumps(params))
        
        response = client.CreateRecord(request)
        if response.RequestId:
            logger.info(f"Record created successfully - Request ID: {response.RequestId}")
            return True
        else:
            logger.error("Failed to create record")
            return False
    except TencentCloudSDKException as err:
        logger.error(f"Error creating record: {err}", exc_info=True)
        return False


def delete_record(key, id, domain, record_id):
    """删除DNS记录"""
    try:
        cred = credential.Credential(key, id)
        client = dnspod_client.DnspodClient(cred, "ap-guangzhou")
        
        request = models.DeleteRecordRequest()
        params = {
            "Domain": domain,
            "RecordId": record_id
        }
        request.from_json_string(json.dumps(params))
        
        response = client.DeleteRecord(request)
        if response.RequestId:
            logger.info(f"Record deleted successfully - Request ID: {response.RequestId}")
            return True
        else:
            logger.error("Failed to delete record")
            return False
    except TencentCloudSDKException as err:
        logger.error(f"Error deleting record: {err}", exc_info=True)
        return False


def update_record(key, id, domain, record_id, sub_domain, record_type, record_line, value):
    """更新DNS记录"""
    try:
        cred = credential.Credential(key, id)
        client = dnspod_client.DnspodClient(cred, "ap-guangzhou")
        
        request = models.ModifyRecordRequest()
        params = {
            "Domain": domain,
            "RecordId": record_id,
            "SubDomain": sub_domain,
            "RecordType": record_type,
            "RecordLine": record_line,
            "Value": value
        }
        request.from_json_string(json.dumps(params))
        
        response = client.ModifyRecord(request)
        if response.RequestId:
            logger.info(f"Record updated successfully - Request ID: {response.RequestId}")
            return True
        else:
            logger.error("Failed to update record")
            return False
    except TencentCloudSDKException as err:
        logger.error(f"Error updating record: {err}", exc_info=True)
        return False


def query_records(secret_id, secret_key, domain):
    
    try:
        # 实例化一个认证对象，入参需要传入腾讯云账户secretId，secretKey
        cred = Credential(secret_id, secret_key)

        # 实例化一个http选项，可选的，没有特殊需求可以跳过
        http_profile = HttpProfile()
        http_profile.endpoint = "dnspod.tencentcloudapi.com"

        # 实例化一个client选项，可选的，没有特殊需求可以跳过
        client_profile = ClientProfile()
        client_profile.httpProfile = http_profile

        # 实例化要请求产品的client对象,clientProfile是可选的
        client = dnspod_client.DnspodClient(cred, "ap-guangzhou")

        # 初始化分页参数
        limit = 100  # 每次查询的记录数
        offset = 0   # 偏移量，用于分页查询
        all_records = []

        while True:
            # 实例化一个请求对象,每个接口都会对应一个request对象
            req = models.DescribeRecordListRequest()

            # 填充请求参数,这里request对象的成员变量即对应接口的入参
            req.Domain = domain
            req.Limit = limit
            req.Offset = offset

            # 调用DescribeRecordList方法发起请求
            resp = client.DescribeRecordList(req)
            
            # 将响应转换为字典
            response_dict = json.loads(resp.to_json_string())
            
            # 获取当前页的记录
            records = response_dict.get('RecordList', [])
            all_records.extend(records)
            
            # 如果当前页记录数少于limit，说明已经查询完毕
            if len(records) < limit:
                break
            
            # 增加偏移量以查询下一页
            offset += limit

        return all_records

    except TencentCloudSDKException as err:
        logger.error(f"Error querying records: {err}", exc_info=True)
        return []