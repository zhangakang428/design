"""admin URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf.urls.static import static
from django.urls import path, re_path
from django.views.static import serve

from admin import settings
from business.views.front import *
from system.base.dict import *
from system.base.file import *
from system.base.login import *
from system.base.notice import *
from system.base.permission import *
from system.base.register import *
from system.base.role import *
from system.base.user import *
from business.views.member import *
from business.views.business import *
from business.views.category import *
from business.views.goods import *
from business.views.cart import *
from business.views.comments import *
from business.views.orders import *
from business.views.paytype import *
from business.views.address import *
from business.views.collect import *
from business.views.services import *
from business.views.banner import *
from business.views.front import *
from business.views.recommend import *
from business.views.front import goodsNameWordCloudView, userPurchaseBehaviorSummaryView, userActivityDistributionView, purchaseConversionRateView, userCategoryPreferenceView, userCategoryRetentionView, purchaseIntentionPredictionView, categoryPurchaseFrequencyView, categoryPurchaseAmountView, categoryUserStickinessView, categoryPredictionAccuracyView, userCategoryKeywordAnalysisView, regionUserPurchasePreferenceView, regionUserPurchasePowerView, regionUserActivityTrendView, regionUserBehaviorIntensityView, topRegionUserPurchasePowerView, cityUserPurchaseBehaviorTrendView
from business.views.import_data import ImportDataToHDFS, SparkRegionUserPurchasePreferenceView, SparkRegionUserPurchasePowerView, SparkUserCategoryPreferenceView, SparkCategoryPurchaseFrequencyView, SparkUserCategoryRetentionView, SparkCategoryPurchaseAmountView, SparkRegionUserActivityTrendView, SparkRegionUserBehaviorIntensityView, SparkTopRegionUserPurchasePowerView, SparkUserActivityDistributionView, SparkPurchaseConversionRateView, SparkPurchaseIntentionPredictionView, SparkCityUserPurchaseBehaviorTrendView


urlpatterns = [
    path('login', LoginView.as_view()),
    path('puser', Puser.as_view()),
    path('register', RegisterView.as_view()),
    path('logout/<str:id>', LogoutView.as_view()),
    path('user', UserView.as_view(),name="user"),
    path('user/<int:pk>', UserView.as_view(), name='user_detail'),
    path('user/page', UserPageView.as_view(), name="user_page"),
    path('user/del/batch', UserBatchDeleteAPIView.as_view(),name="user_batch_delete"),
    path('user/export', UserExport.as_view(),name="user_export"),
    path('updateUser', UserInfoUpdate.as_view(),name="user_info_update"),
    path('updateAvatar', UserAvatarUpdate.as_view(), name="user_info_avatar"),
    path('password/change', UserUpdatePwd.as_view(),name="user_update_pwd"),
    path('role', RoleView.as_view(),name="role"),
    path('role/<int:pk>', RoleView.as_view(), name='role_detail'),
    path('role/page', RolePageView.as_view(), name="role_page"),
    path('role/del/batch', RoleBatchDeleteAPIView.as_view(), name="role_batch_delete"),
    path('role/export', RoleExport.as_view(),name="role_export"),
    path('permission', PermissionView.as_view(),name="permission"),
    path('permission/<int:pk>', PermissionView.as_view(), name='permission_delete'),
    path('permission/del/batch', PermissionBatchDeleteAPIView.as_view(), name="permission_batch_delete"),
    path('permission/export', PermissionExport.as_view(),name="permission_export"),
    path('dict', DictView.as_view(), name="dict"),
    path('dict/<int:pk>', DictView.as_view(), name='dict_detail'),
    path('dict/page', DictPageView.as_view(), name="dict_page"),
    path('dict/del/batch', DictBatchDeleteAPIView.as_view(), name="dict_batch_delete"),
    path('dict/export', DictExport.as_view(),name="dict_export"),
    path('file/upload', FileUploadView.as_view(),name="file_upload"),
    path('file/uploadImg', FileUploadEditorView.as_view(),name="file_upload_editor"),
    path('notice', NoticeView.as_view(), name="notice"),
    path('notice/<int:pk>', NoticeView.as_view(), name='notice_detail'),
    path('notice/page', NoticePageView.as_view(), name="notice_page"),
    path('notice/del/batch', NoticeBatchDeleteAPIView.as_view(), name="notice_batch_delete"),
    path('notice/export', NoticeExport.as_view(), name="notice_export"),

    # 用户
    path('member', MemberView.as_view(), name="member"),
    path('member/<int:pk>', MemberView.as_view(), name='member_detail'),
    path('member/page', MemberPageView.as_view(), name="member_page"),
    path('member/del/batch', MemberBatchDeleteAPIView.as_view(), name="member_batch_delete"),
    path('member/export', MemberExport.as_view(), name="member_export"),
    path('front/member/user/<int:userId>', getMemberByUserId.as_view(), name="getMemberByUserId"),
    path('front/member/update', UpdateMember.as_view(), name="UpdateMember"),
    # 商家
    path('business', BusinessView.as_view(), name="business"),
    path('business/<int:pk>', BusinessView.as_view(), name='business_detail'),
    path('business/page', BusinessPageView.as_view(), name="business_page"),
    path('business/del/batch', BusinessBatchDeleteAPIView.as_view(), name="business_batch_delete"),
    path('business/export', BusinessExport.as_view(), name="business_export"),
    path('front/business/user/<int:userId>', getBusinessByUserId.as_view(), name="getBusinessByUserId"),
    path('front/business/update', UpdateBusiness.as_view(), name="UpdateBusiness"),

    # 商品分类
    path('category', CategoryView.as_view(), name="category"),
    path('category/<int:pk>', CategoryView.as_view(), name='category_detail'),
    path('category/page', CategoryPageView.as_view(), name="category_page"),
    path('category/del/batch', CategoryBatchDeleteAPIView.as_view(), name="category_batch_delete"),
    path('category/export', CategoryExport.as_view(), name="category_export"),
    path('front/category/update', UpdateCategory.as_view(), name="UpdateCategory"),
    # 服装商品
    path('goods', GoodsView.as_view(), name="goods"),
    path('goods/<int:pk>', GoodsView.as_view(), name='goods_detail'),
    path('goods/page', GoodsPageView.as_view(), name="goods_page"),
    path('goods/del/batch', GoodsBatchDeleteAPIView.as_view(), name="goods_batch_delete"),
    path('goods/export', GoodsExport.as_view(), name="goods_export"),
    path('front/goods/update', UpdateGoods.as_view(), name="UpdateGoods"),
    # 购物车
    path('cart', CartView.as_view(), name="cart"),
    path('cart/<int:pk>', CartView.as_view(), name='cart_detail'),
    path('cart/page', CartPageView.as_view(), name="cart_page"),
    path('cart/del/batch', CartBatchDeleteAPIView.as_view(), name="cart_batch_delete"),
    path('cart/export', CartExport.as_view(), name="cart_export"),
    path('front/cart/update', UpdateCart.as_view(), name="UpdateCart"),
    # 订单评论
    path('comments', CommentsView.as_view(), name="comments"),
    path('comments/<int:pk>', CommentsView.as_view(), name='comments_detail'),
    path('comments/page', CommentsPageView.as_view(), name="comments_page"),
    path('comments/del/batch', CommentsBatchDeleteAPIView.as_view(), name="comments_batch_delete"),
    path('comments/export', CommentsExport.as_view(), name="comments_export"),
    path('front/comments/update', UpdateComments.as_view(), name="UpdateComments"),
    # 服装订单
    path('orders', OrdersView.as_view(), name="orders"),
    path('orders/<int:pk>', OrdersView.as_view(), name='orders_detail'),
    path('orders/page', OrdersPageView.as_view(), name="orders_page"),
    path('orders/del/batch', OrdersBatchDeleteAPIView.as_view(), name="orders_batch_delete"),
    path('orders/export', OrdersExport.as_view(), name="orders_export"),
    path('front/orders/update', UpdateOrders.as_view(), name="UpdateOrders"),
    # 支付方式
    path('paytype', PaytypeView.as_view(), name="paytype"),
    path('paytype/<int:pk>', PaytypeView.as_view(), name='paytype_detail'),
    path('paytype/page', PaytypePageView.as_view(), name="paytype_page"),
    path('paytype/del/batch', PaytypeBatchDeleteAPIView.as_view(), name="paytype_batch_delete"),
    path('paytype/export', PaytypeExport.as_view(), name="paytype_export"),
    path('front/paytype/update', UpdatePaytype.as_view(), name="UpdatePaytype"),
    # 收货地址
    path('address', AddressView.as_view(), name="address"),
    path('address/<int:pk>', AddressView.as_view(), name='address_detail'),
    path('address/page', AddressPageView.as_view(), name="address_page"),
    path('address/del/batch', AddressBatchDeleteAPIView.as_view(), name="address_batch_delete"),
    path('address/export', AddressExport.as_view(), name="address_export"),
    path('front/address/update', UpdateAddress.as_view(), name="UpdateAddress"),
    # 服装收藏
    path('collect', CollectView.as_view(), name="collect"),
    path('collect/<int:pk>', CollectView.as_view(), name='collect_detail'),
    path('collect/page', CollectPageView.as_view(), name="collect_page"),
    path('collect/del/batch', CollectBatchDeleteAPIView.as_view(), name="collect_batch_delete"),
    path('collect/export', CollectExport.as_view(), name="collect_export"),
    path('front/collect/update', UpdateCollect.as_view(), name="UpdateCollect"),
    # 商家售后服务
    path('services', ServicesView.as_view(), name="services"),
    path('services/<int:pk>', ServicesView.as_view(), name='services_detail'),
    path('services/page', ServicesPageView.as_view(), name="services_page"),
    path('services/del/batch', ServicesBatchDeleteAPIView.as_view(), name="services_batch_delete"),
    path('services/export', ServicesExport.as_view(), name="services_export"),
    path('front/services/update', UpdateServices.as_view(), name="UpdateServices"),
	
    # 轮播图
    path('banner', BannerView.as_view(), name="banner"),
    path('banner/<int:pk>', BannerView.as_view(), name='banner_detail'),
    path('banner/page', BannerPageView.as_view(), name="banner_page"),
    path('banner/del/batch', BannerBatchDeleteAPIView.as_view(), name="banner_batch_delete"),
    path('banner/export', BannerExport.as_view(), name="banner_export"),

    # 前台-用户
    path('front/user/list', UserListDetail.as_view(), name="front_user_list"),
    path('front/user/<int:pk>', UserListDetail.as_view(), name='front_user_detail'),
    path('front/user/page', UserPage.as_view(), name="front_user_page"),
    # 前台-网站公告
    path('front/notice/list', NoticeListDetail.as_view(), name="front_notice_list"),
    path('front/notice/<int:pk>', NoticeListDetail.as_view(), name='front_notice_detail'),
    path('front/notice/page', NoticePage.as_view(), name="front_notice_page"),
    # 前台-轮播图
    path('front/banner/list', BannerListDetail.as_view(), name="front_banner_list"),
    path('front/banner', BannerListDetail.as_view(), name="front_banner"),
    path('front/banner/<int:pk>', BannerListDetail.as_view(), name='front_banner_detail'),
    path('front/banner/page', BannerPage.as_view(), name='front_banner_page'),
    path('front/banner/mypage', BannerMyPage.as_view(), name='front_banner_mypage'),
    # 前台-用户
    path('front/member/list', MemberListDetail.as_view(), name="front_member_list"),
    path('front/member', MemberListDetail.as_view(), name="front_member"),
    path('front/member/<int:pk>', MemberListDetail.as_view(), name='front_member_detail'),
    path('front/member/page', MemberPage.as_view(), name='front_member_page'),
    path('front/member/mypage', MemberMyPage.as_view(), name='front_member_mypage'),
    # 前台-商家
    path('front/business/list', BusinessListDetail.as_view(), name="front_business_list"),
    path('front/business', BusinessListDetail.as_view(), name="front_business"),
    path('front/business/<int:pk>', BusinessListDetail.as_view(), name='front_business_detail'),
    path('front/business/page', BusinessPage.as_view(), name='front_business_page'),
    path('front/business/mypage', BusinessMyPage.as_view(), name='front_business_mypage'),
    # 前台-商品分类
    path('front/category/list', CategoryListDetail.as_view(), name="front_category_list"),
    path('front/category', CategoryListDetail.as_view(), name="front_category"),
    path('front/category/<int:pk>', CategoryListDetail.as_view(), name='front_category_detail'),
    path('front/category/page', CategoryPage.as_view(), name='front_category_page'),
    path('front/category/mypage', CategoryMyPage.as_view(), name='front_category_mypage'),
    # 前台-浏览服装商品
    path('front/goods/list', GoodsListDetail.as_view(), name="front_goods_list"),
    path('front/goods', GoodsListDetail.as_view(), name="front_goods"),
    path('front/goods/<int:pk>', GoodsListDetail.as_view(), name='front_goods_detail'),
    path('front/goods/page', GoodsPage.as_view(), name='front_goods_page'),
    path('front/goods/mypage', GoodsMyPage.as_view(), name='front_goods_mypage'),
    # 前台-购物车
    path('front/cart/list', CartListDetail.as_view(), name="front_cart_list"),
    path('front/cart', CartListDetail.as_view(), name="front_cart"),
    path('front/cart/<int:pk>', CartListDetail.as_view(), name='front_cart_detail'),
    path('front/cart/page', CartPage.as_view(), name='front_cart_page'),
    path('front/cart/mypage', CartMyPage.as_view(), name='front_cart_mypage'),
    # 前台-订单评论
    path('front/comments/list', CommentsListDetail.as_view(), name="front_comments_list"),
    path('front/comments', CommentsListDetail.as_view(), name="front_comments"),
    path('front/comments/<int:pk>', CommentsListDetail.as_view(), name='front_comments_detail'),
    path('front/comments/page', CommentsPage.as_view(), name='front_comments_page'),
    path('front/comments/mypage', CommentsMyPage.as_view(), name='front_comments_mypage'),
    # 前台-服装商品订单
    path('front/orders/list', OrdersListDetail.as_view(), name="front_orders_list"),
    path('front/orders', OrdersListDetail.as_view(), name="front_orders"),
    path('front/orders/<int:pk>', OrdersListDetail.as_view(), name='front_orders_detail'),
    path('front/orders/page', OrdersPage.as_view(), name='front_orders_page'),
    path('front/orders/mypage', OrdersMyPage.as_view(), name='front_orders_mypage'),
    # 前台-支付方式
    path('front/paytype/list', PaytypeListDetail.as_view(), name="front_paytype_list"),
    path('front/paytype', PaytypeListDetail.as_view(), name="front_paytype"),
    path('front/paytype/<int:pk>', PaytypeListDetail.as_view(), name='front_paytype_detail'),
    path('front/paytype/page', PaytypePage.as_view(), name='front_paytype_page'),
    path('front/paytype/mypage', PaytypeMyPage.as_view(), name='front_paytype_mypage'),
    # 前台-收货地址
    path('front/address/list', AddressListDetail.as_view(), name="front_address_list"),
    path('front/address', AddressListDetail.as_view(), name="front_address"),
    path('front/address/<int:pk>', AddressListDetail.as_view(), name='front_address_detail'),
    path('front/address/page', AddressPage.as_view(), name='front_address_page'),
    path('front/address/mypage', AddressMyPage.as_view(), name='front_address_mypage'),
    # 前台-服装品收藏
    path('front/collect/list', CollectListDetail.as_view(), name="front_collect_list"),
    path('front/collect', CollectListDetail.as_view(), name="front_collect"),
    path('front/collect/<int:pk>', CollectListDetail.as_view(), name='front_collect_detail'),
    path('front/collect/page', CollectPage.as_view(), name='front_collect_page'),
    path('front/collect/mypage', CollectMyPage.as_view(), name='front_collect_mypage'),
    # 前台-商家售后服务
    path('front/services/list', ServicesListDetail.as_view(), name="front_services_list"),
    path('front/services', ServicesListDetail.as_view(), name="front_services"),
    path('front/services/<int:pk>', ServicesListDetail.as_view(), name='front_services_detail'),
    path('front/services/page', ServicesPage.as_view(), name='front_services_page'),
    path('front/services/mypage', ServicesMyPage.as_view(), name='front_services_mypage'),

    #修改购物车
    path('front/cart/update', UpdateCart.as_view(), name="front_updateCart"),

    #修改收货地址
    path('front/address/update', UpdateAddress.as_view(), name="front_updateaddress"),
    #设置默认收货地址
    path('front/address/setDefault/<int:pk>', UpdateAddressDefault.as_view(), name="front_updateaddress_default"),

    #添加/修改订单
    path('front/orders/update', UpdateOrders.as_view(), name="front_updateOrders"),
    #取消订单
    path('front/orders/cancel/<int:pk>', CancelOrders.as_view(), name="front_cancelOrders"),

    #查看订单评价
    path('front/comments/tree', CommentsTree.as_view(), name="front_comments_tree"),
    #添加/修改订单评价
    path('front/comments/update', UpdateComments.as_view(), name="front_updatecomments"),

    #统计-商品分类数量
    path('statistics/categoryCount', categoryCountView.as_view(), name="statistics_categoryCount"),
    #统计-商品数量
    path('statistics/goodsCount', goodsCountView.as_view(), name="statistics_goodsCount"),
    #统计-订单数量
    path('statistics/ordersCount', ordersCountView.as_view(), name="statistics_ordersCount"),
    #统计-评价数量
    path('statistics/commentsCount', commentsCountView.as_view(), name="statistics_commentsCount"),
    #统计-商品分类数量统计
    path('statistics/goodsCategory', goodsCategoryView.as_view(), name="statistics_goodsCategory"),
    #统计-服装销量统计图
    path('statistics/orderSalary', orderSalaryView.as_view(), name="statistics_orderSalary"),


    # 服装收藏
    path('front/collect/update', UpdateCollect.as_view(), name="front_updateproducecollect"),
    path('front/collect/collect/<int:goodsId>/<int:userId>', CheckCollect.as_view(), name="front_checkcollect"),
    path('front/collect/<int:goodsId>/<int:userId>', DeleteCollect.as_view(), name="front_deletecollect"),

    # 修改浏览量
    path('front/goods/views/update/<int:id>', UpdateGoodsViews.as_view(), name="front_goodsupdateviews"),

                  path('front/recommend', UserRecommendView.as_view(), name="front_recommend"),

                  # 统计-不同分类的产品数量
                  path('statistics/categoryGoodsStatis', categoryGoodsStatisView.as_view(),
                       name="statistics_categoryGoodsStatis"),
                  # 统计-不同分类的产品的总销售量
                  path('statistics/categorySalesStatis', categorySalesStatisView.as_view(),
                       name="statistics_categorySalesStatis"),
                  # 统计-不同分类的产品的平均价格
                  path('statistics/categoryPriceStatis', categoryPriceStatisView.as_view(),
                       name="statistics_categoryPriceStatis"),
                  # 统计-各个省份产品数量统计
                  path('statistics/provinceCountStatis', provinceCountStatisView.as_view(),
                       name="statistics_provinceCountStatis"),
                  # 统计-各个省份产品总销售量统计
                  path('statistics/provinceSalesStatis', provinceSalesStatisView.as_view(),
                       name="statistics_provinceSalesStatis"),
                  # 统计-各个省份产品平均价格统计
                  path('statistics/provincePriceStatis', provincePriceStatisView.as_view(),
                       name="statistics_provincePriceStatis"),
                  # 统计-产品销量前10名省份统计
                  path('statistics/provinceTopSalesStatis', provinceTopSalesStatisView.as_view(),
                       name="statistics_provinceTopSalesStatis"),
                  # 统计-产品销量前10名城市统计
                  path('statistics/cityTopSalesStatis', cityTopSalesStatisView.as_view(),
                       name="statistics_cityTopSalesStatis"),

                  # 新增基于订单的统计接口
                  # 统计-基于订单的不同分类的销售量
                  path('statistics/orderCategorySalesStatis', orderCategorySalesStatisView.as_view(),
                       name="statistics_orderCategorySalesStatis"),
                  # 统计-基于订单的不同分类的订单数量
                  path('statistics/orderCategoryCountStatis', orderCategoryCountStatisView.as_view(),
                       name="statistics_orderCategoryCountStatis"),
                  # 统计-基于订单的各个省份销售量统计
                  path('statistics/orderProvinceSalesStatis', orderProvinceSalesStatisView.as_view(),
                       name="statistics_orderProvinceSalesStatis"),
                  # 统计-基于订单的各个省份订单数量统计
                  path('statistics/orderProvinceCountStatis', orderProvinceCountStatisView.as_view(),
                       name="statistics_orderProvinceCountStatis"),
                  # 统计-基于订单的各个城市销售量统计
                  path('statistics/orderCitySalesStatis', orderCitySalesStatisView.as_view(),
                       name="statistics_orderCitySalesStatis"),
                  # 统计-基于订单的城市销售排行榜
                  path('statistics/orderCityTopSalesStatis', orderCityTopSalesStatisView.as_view(),
                       name="statistics_orderCityTopSalesStatis"),
                  # 统计-基于订单的省份销售排行榜
                  path('statistics/orderProvinceTopSalesStatis', orderProvinceTopSalesStatisView.as_view(),
                       name="statistics_orderProvinceTopSalesStatis"),
                  # 统计-服装名称词云图数据
                  path('statistics/goodsNameWordCloud', goodsNameWordCloudView.as_view(),
                       name="statistics_goodsNameWordCloud"),
                  # 统计-月度销售趋势
                  path('statistics/monthlySalesTrend', monthlySalesTrendView.as_view(),
                       name="statistics_monthlySalesTrend"),
                  # 统计-产品价格区间分布
                  path('statistics/priceRangeDistribution', priceRangeDistributionView.as_view(),
                       name="statistics_priceRangeDistribution"),
                  # 统计-产品满意度
                  path('statistics/productSatisfaction', productSatisfactionView.as_view(),
                       name="statistics_productSatisfaction"),

                  # 新增用户购买行为预测统计接口
                  # 统计-用户购买行为摘要
                  path('statistics/userPurchaseBehaviorSummary', userPurchaseBehaviorSummaryView.as_view(),
                       name="statistics_userPurchaseBehaviorSummary"),
                  # 统计-用户活跃度分布
                  path('statistics/userActivityDistribution', userActivityDistributionView.as_view(),
                       name="statistics_userActivityDistribution"),
                  # 统计-购买转化率趋势
                  path('statistics/purchaseConversionRate', purchaseConversionRateView.as_view(),
                       name="statistics_purchaseConversionRate"),
                  # 统计-用户分类购买偏好
                  path('statistics/userCategoryPreference', userCategoryPreferenceView.as_view(),
                       name="statistics_userCategoryPreference"),
                  # 统计-用户分类留存率
                  path('statistics/userCategoryRetention', userCategoryRetentionView.as_view(),
                       name="statistics_userCategoryRetention"),
                  # 统计-购买意向预测
                  path('statistics/purchaseIntentionPrediction', purchaseIntentionPredictionView.as_view(),
                       name="statistics_purchaseIntentionPrediction"),
                  # 统计-分类购买频率
                  path('statistics/categoryPurchaseFrequency', categoryPurchaseFrequencyView.as_view(),
                       name="statistics_categoryPurchaseFrequency"),
                  # 统计-分类购买金额
                  path('statistics/categoryPurchaseAmount', categoryPurchaseAmountView.as_view(),
                       name="statistics_categoryPurchaseAmount"),
                  # 统计-分类用户粘性
                  path('statistics/categoryUserStickiness', categoryUserStickinessView.as_view(),
                       name="statistics_categoryUserStickiness"),
                  # 统计-分类预测准确率
                  path('statistics/categoryPredictionAccuracy', categoryPredictionAccuracyView.as_view(),
                       name="statistics_categoryPredictionAccuracy"),
                  # 统计-用户分类关键词分析
                  path('statistics/userCategoryKeywordAnalysis', userCategoryKeywordAnalysisView.as_view(),
                       name="statistics_userCategoryKeywordAnalysis"),
                  # 统计-地区用户购买偏好
                  path('statistics/regionUserPurchasePreference', regionUserPurchasePreferenceView.as_view(),
                       name="statistics_regionUserPurchasePreference"),
                  # 统计-地区用户购买力
                  path('statistics/regionUserPurchasePower', regionUserPurchasePowerView.as_view(),
                       name="statistics_regionUserPurchasePower"),
                  # 统计-地区用户活跃度趋势
                  path('statistics/regionUserActivityTrend', regionUserActivityTrendView.as_view(),
                       name="statistics_regionUserActivityTrend"),
                  # 统计-地区用户行为强度
                  path('statistics/regionUserBehaviorIntensity', regionUserBehaviorIntensityView.as_view(),
                       name="statistics_regionUserBehaviorIntensity"),
                  # 统计-地区用户购买力排行
                  path('statistics/topRegionUserPurchasePower', topRegionUserPurchasePowerView.as_view(),
                       name="statistics_topRegionUserPurchasePower"),
                  # 统计-城市用户购买行为预测趋势
                  path('statistics/cityUserPurchaseBehaviorTrend', cityUserPurchaseBehaviorTrendView.as_view(),
                       name="statistics_cityUserPurchaseBehaviorTrend"),
                  
                  # 新增导入和Spark统计接口
                  path('import/data/to/hdfs', ImportDataToHDFS.as_view(), name="import_data_to_hdfs"),
                  path('statistics/spark/regionUserPurchasePreference', SparkRegionUserPurchasePreferenceView.as_view(),
                       name="statistics_spark_regionUserPurchasePreference"),
                  path('statistics/spark/regionUserPurchasePower', SparkRegionUserPurchasePowerView.as_view(),
                       name="statistics_spark_regionUserPurchasePower"),
                  path('statistics/spark/userCategoryPreference', SparkUserCategoryPreferenceView.as_view(),
                       name="statistics_spark_userCategoryPreference"),
                  path('statistics/spark/categoryPurchaseFrequency', SparkCategoryPurchaseFrequencyView.as_view(),
                       name="statistics_spark_categoryPurchaseFrequency"),
                  path('statistics/spark/userCategoryRetention', SparkUserCategoryRetentionView.as_view(),
                       name="statistics_spark_userCategoryRetention"),
                  path('statistics/spark/categoryPurchaseAmount', SparkCategoryPurchaseAmountView.as_view(),
                       name="statistics_spark_categoryPurchaseAmount"),
                  path('statistics/spark/regionUserActivityTrend', SparkRegionUserActivityTrendView.as_view(),
                       name="statistics_spark_regionUserActivityTrend"),
                  path('statistics/spark/regionUserBehaviorIntensity', SparkRegionUserBehaviorIntensityView.as_view(),
                       name="statistics_spark_regionUserBehaviorIntensity"),
                  path('statistics/spark/topRegionUserPurchasePower', SparkTopRegionUserPurchasePowerView.as_view(),
                       name="statistics_spark_topRegionUserPurchasePower"),
                  path('statistics/spark/userActivityDistribution', SparkUserActivityDistributionView.as_view(),
                       name="statistics_spark_userActivityDistribution"),
                  path('statistics/spark/purchaseConversionRate', SparkPurchaseConversionRateView.as_view(),
                       name="statistics_spark_purchaseConversionRate"),
                  path('statistics/spark/purchaseIntentionPrediction', SparkPurchaseIntentionPredictionView.as_view(),
                       name="statistics_spark_purchaseIntentionPrediction"),
                  path('statistics/spark/cityUserPurchaseBehaviorTrend', SparkCityUserPurchaseBehaviorTrendView.as_view(),
                       name="statistics_spark_cityUserPurchaseBehaviorTrend"),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)