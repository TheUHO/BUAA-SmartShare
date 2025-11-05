from django.db import models
from django.contrib.auth.models import User


class Item(models.Model):
    """物品模型"""
    
    CATEGORY_CHOICES = [
        ('electronics', '数码产品'),
        ('appliances', '生活电器'), 
        ('sports', '运动器材'),
        ('study', '学习用品'),
        ('transport', '交通工具'),
        ('other', '其他'),
    ]
    
    # 基本信息
    name = models.CharField(max_length=100, verbose_name='物品名称')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, verbose_name='分类')
    description = models.TextField(max_length=500, verbose_name='物品描述')
    image = models.URLField(max_length=500, blank=True, verbose_name='物品图片URL')
    
    # 租赁信息
    rent_price = models.DecimalField(max_digits=8, decimal_places=2, verbose_name='租金(元/天)')
    deposit = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='押金')
    min_days = models.IntegerField(default=1, verbose_name='最短租期(天)')
    max_days = models.IntegerField(default=30, verbose_name='最长租期(天)')
    
    # 其他设置
    delivery_methods = models.JSONField(default=list, verbose_name='交付方式')
    notes = models.TextField(max_length=200, blank=True, verbose_name='备注')
    
    # 元数据
    owner = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='物品所有者')
    is_available = models.BooleanField(default=True, verbose_name='是否可租')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '物品'
        verbose_name_plural = '物品'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
