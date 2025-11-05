from rest_framework import serializers
from .models import Item


class ItemSerializer(serializers.ModelSerializer):
    """物品序列化器"""
    
    owner_name = serializers.CharField(source='owner.username', read_only=True)
    
    class Meta:
        model = Item
        fields = [
            'id', 'name', 'category', 'description', 'image',
            'rent_price', 'deposit', 'min_days', 'max_days',
            'delivery_methods', 'notes', 'owner', 'owner_name',
            'is_available', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'owner', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        # 设置所有者为当前用户
        validated_data['owner'] = self.context['request'].user
        return super().create(validated_data)


class ItemCreateSerializer(serializers.ModelSerializer):
    """物品创建序列化器"""
    
    class Meta:
        model = Item
        fields = [
            'name', 'category', 'description', 'image',
            'rent_price', 'deposit', 'min_days', 'max_days',
            'delivery_methods', 'notes'
        ]
    
    def create(self, validated_data):
        # 设置所有者为当前用户
        validated_data['owner'] = self.context['request'].user
        return super().create(validated_data)