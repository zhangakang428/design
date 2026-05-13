import os
import re

from django.core.wsgi import get_wsgi_application
from openpyxl import load_workbook
from system.utils.configread import config_read
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "admin.settings")
application = get_wsgi_application()
import django
django.setup()

# 数据读取，数据清理，并写入DB
# 获取files目录下的所有.xlsx文件名
from business.models import Category, Goods

Category.objects.all().delete()
Goods.objects.all().delete()
