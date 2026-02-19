"""
敏感数据加密模块
提供 API Key、密码等敏感数据的加密和解密功能
"""

import os
import base64
import logging
from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import json

logger = logging.getLogger(__name__)


class EncryptionManager:
    """加密管理器"""

    def __init__(self, master_key: Optional[str] = None):
        """
        初始化加密管理器

        Args:
            master_key: 主密钥，如果不提供则从环境变量或生成
        """
        self.master_key = master_key or self._get_or_create_master_key()
        self.cipher = self._create_cipher()

    def _get_or_create_master_key(self) -> str:
        """获取或创建主密钥"""
        # 尝试从环境变量获取
        master_key = os.getenv("ENCRYPTION_MASTER_KEY")

        if not master_key:
            # 尝试从文件加载
            key_file = os.path.join(
                os.getenv("DATA_DIR", "backend/data"),
                ".encryption_key"
            )

            if os.path.exists(key_file):
                try:
                    with open(key_file, 'rb') as f:
                        master_key = f.read().decode()
                    logger.info("[加密管理器] 从文件加载主密钥")
                except Exception as e:
                    logger.error(f"[加密管理器] 加载密钥文件失败: {e}")
                    master_key = self._generate_master_key(key_file)
            else:
                master_key = self._generate_master_key(key_file)
        else:
            logger.info("[加密管理器] 从环境变量加载主密钥")

        return master_key

    def _generate_master_key(self, key_file: str) -> str:
        """生成新的主密钥"""
        from cryptography.fernet import Fernet
        master_key = Fernet.generate_key().decode()

        # 保存到文件
        try:
            os.makedirs(os.path.dirname(key_file), exist_ok=True)
            with open(key_file, 'wb') as f:
                f.write(master_key.encode())
            logger.info(f"[加密管理器] 生成新主密钥并保存到: {key_file}")
        except Exception as e:
            logger.error(f"[加密管理器] 保存密钥文件失败: {e}")

        return master_key

    def _create_cipher(self) -> Fernet:
        """创建加密器"""
        try:
            return Fernet(self.master_key.encode())
        except Exception as e:
            logger.error(f"[加密管理器] 创建加密器失败: {e}")
            # 使用base64编码确保密钥格式正确
            encoded_key = base64.urlsafe_b64encode(
                self.master_key.encode().ljust(32, b'\0')
            )
            return Fernet(encoded_key)

    def encrypt(self, data: str) -> str:
        """
        加密字符串数据

        Args:
            data: 明文字符串

        Returns:
            str: 加密后的字符串（base64编码）
        """
        if not data:
            return ""

        try:
            encrypted = self.cipher.encrypt(data.encode())
            return base64.urlsafe_b64encode(encrypted).decode()
        except Exception as e:
            logger.error(f"[加密管理器] 加密失败: {e}")
            raise ValueError("加密失败") from e

    def decrypt(self, encrypted_data: str) -> str:
        """
        解密字符串数据

        Args:
            encrypted_data: 加密的字符串（base64编码）

        Returns:
            str: 明文字符串
        """
        if not encrypted_data:
            return ""

        try:
            encrypted = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted = self.cipher.decrypt(encrypted)
            return decrypted.decode()
        except Exception as e:
            logger.error(f"[加密管理器] 解密失败: {e}")
            raise ValueError("解密失败") from e

    def encrypt_dict(self, data: dict) -> str:
        """
        加密字典数据

        Args:
            data: 字典数据

        Returns:
            str: 加密后的字符串（base64编码）
        """
        json_str = json.dumps(data, ensure_ascii=False)
        return self.encrypt(json_str)

    def decrypt_dict(self, encrypted_data: str) -> dict:
        """
        解密字典数据

        Args:
            encrypted_data: 加密的字符串（base64编码）

        Returns:
            dict: 解密后的字典
        """
        json_str = self.decrypt(encrypted_data)
        return json.loads(json_str)

    def encrypt_api_key(self, api_key: str, provider: str = "default") -> dict:
        """
        加密 API Key

        Args:
            api_key: API Key
            provider: 提供商名称（如 openai, anthropic）

        Returns:
            dict: 加密后的API Key信息
        """
        return {
            "provider": provider,
            "encrypted_key": self.encrypt(api_key),
            "encrypted": True
        }

    def decrypt_api_key(self, encrypted_data: dict) -> str:
        """
        解密 API Key

        Args:
            encrypted_data: 加密的API Key信息

        Returns:
            str: API Key
        """
        if not encrypted_data.get("encrypted"):
            return encrypted_data.get("api_key", "")

        return self.decrypt(encrypted_data.get("encrypted_key", ""))

    def encrypt_multiple(self, data_dict: dict) -> dict:
        """
        加密字典中的敏感字段

        Args:
            data_dict: 包含敏感字段的字典

        Returns:
            dict: 加密后的字典
        """
        # 定义需要加密的字段
        sensitive_fields = [
            'api_key', 'token', 'password', 'secret',
            'access_key', 'secret_key', 'private_key'
        ]

        encrypted_dict = {}
        for key, value in data_dict.items():
            if key in sensitive_fields and value:
                encrypted_dict[f"encrypted_{key}"] = self.encrypt(str(value))
                encrypted_dict[f"{key}_encrypted"] = True
            else:
                encrypted_dict[key] = value

        return encrypted_dict

    def decrypt_multiple(self, encrypted_dict: dict) -> dict:
        """
        解密字典中的加密字段

        Args:
            encrypted_dict: 包含加密字段的字典

        Returns:
            dict: 解密后的字典
        """
        decrypted_dict = {}

        for key, value in encrypted_dict.items():
            if key.startswith("encrypted_"):
                original_key = key.replace("encrypted_", "")
                if f"{original_key}_encrypted" in encrypted_dict:
                    try:
                        decrypted_dict[original_key] = self.decrypt(value)
                    except Exception as e:
                        logger.error(f"[加密管理器] 解密字段 {original_key} 失败: {e}")
                        decrypted_dict[original_key] = value
            elif not key.endswith("_encrypted"):
                decrypted_dict[key] = value

        return decrypted_dict


class APIKeyManager:
    """API Key 管理器"""

    def __init__(self, encryption_manager: EncryptionManager = None):
        self.encryption_manager = encryption_manager or EncryptionManager()
        self.storage_path = os.path.join(
            os.getenv("DATA_DIR", "backend/data"),
            "api_keys.json"
        )
        self.api_keys: dict = {}
        self._load_keys()

    def _load_keys(self):
        """从文件加载API Keys"""
        try:
            if os.path.exists(self.storage_path):
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    self.api_keys = json.load(f)
                logger.info(f"[API Key管理器] 加载了 {len(self.api_keys)} 个API Key")
        except Exception as e:
            logger.error(f"[API Key管理器] 加载API Keys失败: {e}")
            self.api_keys = {}

    def _save_keys(self):
        """保存API Keys到文件"""
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.api_keys, f, indent=2, ensure_ascii=False)
            logger.info("[API Key管理器] API Keys已保存")
        except Exception as e:
            logger.error(f"[API Key管理器] 保存API Keys失败: {e}")

    def add_api_key(
        self,
        provider: str,
        api_key: str,
        name: str = None,
        description: str = None
    ) -> bool:
        """
        添加 API Key

        Args:
            provider: 提供商名称
            api_key: API Key
            name: 别名
            description: 描述

        Returns:
            bool: 是否成功
        """
        try:
            key_id = f"{provider}_{name or 'default'}"

            # 加密API Key
            encrypted_data = self.encryption_manager.encrypt_api_key(api_key, provider)

            self.api_keys[key_id] = {
                "id": key_id,
                "provider": provider,
                "name": name,
                "description": description,
                **encrypted_data,
                "created_at": self._get_timestamp(),
                "updated_at": self._get_timestamp()
            }

            self._save_keys()
            logger.info(f"[API Key管理器] 添加API Key: {key_id}")
            return True
        except Exception as e:
            logger.error(f"[API Key管理器] 添加API Key失败: {e}")
            return False

    def get_api_key(self, provider: str, name: str = None) -> Optional[str]:
        """
        获取 API Key

        Args:
            provider: 提供商名称
            name: 别名

        Returns:
            str: API Key（解密后）
        """
        key_id = f"{provider}_{name or 'default'}"

        if key_id not in self.api_keys:
            return None

        try:
            return self.encryption_manager.decrypt_api_key(self.api_keys[key_id])
        except Exception as e:
            logger.error(f"[API Key管理器] 解密API Key失败: {e}")
            return None

    def list_api_keys(self, include_encrypted: bool = False) -> list:
        """
        列出所有 API Key

        Args:
            include_encrypted: 是否包含加密的API Key值

        Returns:
            list: API Key列表
        """
        result = []
        for key_id, key_data in self.api_keys.items():
            info = {
                "id": key_id,
                "provider": key_data["provider"],
                "name": key_data.get("name"),
                "description": key_data.get("description"),
                "created_at": key_data["created_at"],
                "updated_at": key_data["updated_at"]
            }

            if include_encrypted:
                info["encrypted_key"] = key_data.get("encrypted_key")

            result.append(info)

        return result

    def delete_api_key(self, provider: str, name: str = None) -> bool:
        """
        删除 API Key

        Args:
            provider: 提供商名称
            name: 别名

        Returns:
            bool: 是否成功
        """
        key_id = f"{provider}_{name or 'default'}"

        if key_id not in self.api_keys:
            return False

        del self.api_keys[key_id]
        self._save_keys()
        logger.info(f"[API Key管理器] 删除API Key: {key_id}")
        return True

    def update_api_key(
        self,
        provider: str,
        api_key: str,
        name: str = None,
        description: str = None
    ) -> bool:
        """
        更新 API Key

        Args:
            provider: 提供商名称
            api_key: 新的API Key
            name: 别名
            description: 描述

        Returns:
            bool: 是否成功
        """
        return self.add_api_key(provider, api_key, name, description)

    def _get_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()

    def rotate_master_key(self, new_master_key: str) -> bool:
        """
        轮换主密钥（重新加密所有API Keys）

        Args:
            new_master_key: 新的主密钥

        Returns:
            bool: 是否成功
        """
        try:
            # 创建新的加密管理器
            new_encryption = EncryptionManager(new_master_key)

            # 重新加密所有API Keys
            decrypted_keys = {}
            for key_id, key_data in self.api_keys.items():
                decrypted_key = self.encryption_manager.decrypt_api_key(key_data)
                encrypted_data = new_encryption.encrypt_api_key(
                    decrypted_key,
                    key_data["provider"]
                )

                decrypted_keys[key_id] = {
                    **key_data,
                    **encrypted_data,
                    "updated_at": self._get_timestamp()
                }

            # 更新存储
            self.api_keys = decrypted_keys
            self.encryption_manager = new_encryption
            self._save_keys()

            logger.info("[API Key管理器] 主密钥轮换完成")
            return True
        except Exception as e:
            logger.error(f"[API Key管理器] 主密钥轮换失败: {e}")
            return False


# 全局加密管理器
_global_encryption: Optional[EncryptionManager] = None
_global_api_key_manager: Optional[APIKeyManager] = None


def get_encryption_manager() -> EncryptionManager:
    """获取全局加密管理器单例"""
    global _global_encryption
    if _global_encryption is None:
        _global_encryption = EncryptionManager()
    return _global_encryption


def get_api_key_manager() -> APIKeyManager:
    """获取全局API Key管理器单例"""
    global _global_api_key_manager
    if _global_api_key_manager is None:
        _global_api_key_manager = APIKeyManager(get_encryption_manager())
    return _global_api_key_manager


def init_encryption(master_key: str = None):
    """初始化加密管理器"""
    global _global_encryption, _global_api_key_manager
    _global_encryption = EncryptionManager(master_key)
    _global_api_key_manager = APIKeyManager(_global_encryption)
    logger.info("[加密管理器] 全局实例已初始化")
