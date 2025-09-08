cols_name_dict = {'dt': '日期', 'hotline': '热线进线量', 'online': '在线进线量', 'yichang': '异常', 'xiaochengxu': '小程序', 'dy_hotline': '抖音电话', 'ks_hotline': '快手电话', 'dy_online': '抖音在线', 'dy_online_2': '抖音二线', 'dy_online_3': '抖音三线', 'ks_online_2': '快手二线', 'hotline_sq': 'bc电话_宿迁', 'hotline_dt': 'bc电话_大同', 'hotline_zkf': 'bc电话_众客服', 'online_sq': 'bc在线_宿迁', 'online_dt': 'bc在线_大同', 'online_zkf': 'bc在线_众客服', 'xcx_sq': '小程序_宿迁', 'yc_sq': '异常_宿迁', 'yc_dt': '异常_大同', 'yc_zkf': '异常_众客服', 'lp_bj_de': '北京_大额理赔', 'lp_bj_xe': '北京_小额理赔', 'lp_bj_yz': '北京_邮政', 'lp_cd_bd': '成都_被动', 'lp_cd_yz': '成都_邮政', 'lp_gz_de': '广州_大额理赔', 'lp_gz_xe': '广州_小额理赔', 'lp_gz_yz': '广州_邮政', 'lp_sh_bd': '上海_被动', 'lp_sh_yz': '上海_邮政', 'lp_sy_de': '沈阳_大额理赔', 'lp_sy_xe': '沈阳_小额理赔', 'lp_sy_yz': '沈阳_邮政', 'lp_wh_de': '武汉_大额理赔', 'lp_wh_xe': '武汉_小额理赔', 'lp_wh_yz': '武汉_邮政', 'lp_xa_de': '西安_大额理赔', 'lp_xa_xe': '西安_小额理赔', 'lp_xa_yz': '西安_邮政', 'fj_worker_fut': '分拣提报用工计划', 'fj_worker_his': '分拣实际出勤', 'fj_worker_algo': '分拣算法推荐', 'fj_worker_yx': '分拣一线排班', 'cn_ck_rate': '仓内出库及时率', 'cn_real_worker': '仓内历史出勤', 'lost_destination': '目的丢失质控', 'lost_start': '始发丢失质控', 'lost_transform': '中转丢失质控', 'lost_zy': '自营报丢', 'damage_zy': '自营破损', 'damage_sq': '售前破损', 'ofc_stock_4h': '暂停时长小于4h', 'ofc_stock_12h': '暂停时长4_12h', 'ofc_stock_7d': '暂停时长2_7天', 'ofc_stock_2d': '暂停时长1_2天', 'ofc_stock_15d': '暂停时长7_15天', 'ofc_stock_24h': '暂停时长12_24h', 'ofc_stock_30d': '暂停时长15_30天', 'ofc_stock_30d_larger': '30天以上', 'fj_stock_1d': '分拣积压0_1天', 'fj_stock_2d': '分拣积压1_2天', 'fj_stock_3d': '分拣积压2_3天', 'fj_stock_4d': '分拣积压3_4天', 'fj_stock_5d': '分拣积压4_5天', 'fj_stock_6d': '分拣积压5_6天', 'fj_stock_7d': '分拣积压6_7天', 'fj_stock_1m': '分拣积压7天到1个月', 'ls_stock_1d': '揽收积压0_1天', 'ls_stock_2d': '揽收积压1_2天', 'ls_stock_3d': '揽收积压2_3天', 'ls_stock_4d': '揽收积压3_4天', 'ls_stock_5d': '揽收积压4_5天', 'ls_stock_6d': '揽收积压5_6天', 'ls_stock_7d': '揽收积压6_7天', 'ls_stock_1m': '揽收积压7天到1个月', 'fc_stock_1d': '发车积压0_1天', 'fc_stock_2d': '发车积压1_2天', 'fc_stock_3d': '发车积压2_3天', 'fc_stock_4d': '发车积压3_4天', 'fc_stock_5d': '发车积压4_5天', 'fc_stock_6d': '发车积压5_6天', 'fc_stock_7d': '发车积压6_7天', 'fc_stock_1m': '发车积压7天到1个月', 'des_stock_1d': '目的终端妥投积压0_1天', 'des_stock_2d': '目的终端妥投积压1_2天', 'des_stock_3d': '目的终端妥投积压2_3天', 'des_stock_4d': '目的终端妥投积压3_4天', 'des_stock_5d': '目的终端妥投积压4_5天', 'des_stock_6d': '目的终端妥投积压5_6天', 'des_stock_7d': '目的终端妥投积压6_7天', 'des_stock_1m': '目的终端妥投积压7天到1个月', 'ls_rate': '揽收及时率', 'zy_rate': '转运及时率', 'fj_rate': '分拣及时率', 'ys_rate': '运输及时率', 'ps_rate': '派送及时率', 'waybill_lh': '领航单量', 'cancel_ls': '揽收环节取消', 'cancel_xcc': '下传仓取消', 'cus_lszq': '客户原因预约揽收再取', 'cus_ttzt': '客户原因预约妥投再投', 'num_tt': '妥投量', 'num_ztsj': '自提上架量', 'num_rej': '拒收量', 'weekday': '是否周中', 'holiday': '节假日', 'promotion': '促销', 'gov_activity': '政府活动', 'waybill_forecast': '预测运单', 'imperfect_gyl': '未完美时效单量_供应链完美', 'imperfect_kk': '未完美时效单量_快快完美', 'imperfect_zy': '未完美时效单量_自营完美', 'hotline_rate': '全国电话接起率', 'online_rate': '全国在线接起率', 'waybill_dy_pos': '抖音正向单量', 'waybill_dy_neg': '抖音逆向单量', 'waybill_ks_pos': '快手正向', 'waybill_ks_neg': '快手逆向', 'fj_rx': '分拣场地人效', 'zxd': '咨询单', 'zxd_dt': '咨询单_大同', 'zxd_sq': '咨询单_宿迁', 'bj_other_extreme_weather': '北京_其他极端天气', 'bj_normal_weather': '北京_正常天气', 'bj_wind_weather': '北京_大风蓝色预警天气', 'bj_cold_weather': '北京_低冻天气城市数量', 'bj_hot_weather': '北京_高温预警天气城市数量', 'bj_extreme_weather': '北京_极端天气', 'gz_other_extreme_weather': '广州_其他极端天气', 'gz_normal_weather': '广州_正常天气', 'gz_wind_weather': '广州_大风蓝色预警天气', 'gz_cold_weather': '广州_低冻天气城市数量', 'gz_hot_weather': '广州_高温预警天气城市数量', 'gz_extreme_weather': '广州_极端天气', 'wh_other_extreme_weather': '武汉_其他极端天气', 'wh_normal_weather': '武汉_正常天气', 'wh_wind_weather': '武汉_大风蓝色预警天气', 'wh_cold_weather': '武汉_低冻天气城市数量', 'wh_hot_weather': '武汉_高温预警天气城市数量', 'wh_extreme_weather': '武汉_极端天气', 'sy_other_extreme_weather': '沈阳_其他极端天气', 'sy_normal_weather': '沈阳_正常天气', 'sy_wind_weather': '沈阳_大风蓝色预警天气', 'sy_cold_weather': '沈阳_低冻天气城市数量', 'sy_hot_weather': '沈阳_高温预警天气城市数量', 'sy_extreme_weather': '沈阳_极端天气', 'xa_other_extreme_weather': '西安_其他极端天气', 'xa_normal_weather': '西安_正常天气', 'xa_wind_weather': '西安_大风蓝色预警天气', 'xa_cold_weather': '西安_低冻天气城市数量', 'xa_hot_weather': '西安_高温预警天气城市数量', 'xa_extreme_weather': '西安_极端天气', 'sh_other_extreme_weather': '上海_其他极端天气', 'sh_normal_weather': '上海_正常天气', 'sh_wind_weather': '上海_大风蓝色预警天气', 'sh_cold_weather': '上海_低冻天气城市数量', 'sh_hot_weather': '上海_高温预警天气城市数量', 'sh_extreme_weather': '上海_极端天气', 'cd_other_extreme_weather': '成都_其他极端天气', 'cd_normal_weather': '成都_正常天气', 'cd_wind_weather': '成都_大风蓝色预警天气', 'cd_cold_weather': '成都_低冻天气城市数量', 'cd_hot_weather': '成都_高温预警天气城市数量', 'cd_extreme_weather': '成都_极端天气', 'whole_other_extreme_weather': '其他极端天气', 'whole_normal_weather': '正常天气', 'whole_wind_weather': '大风蓝色预警天气', 'whole_cold_weather': '低冻天气城市数量', 'whole_hot_weather': '高温预警天气城市数量', 'whole_extreme_weather': '极端天气', 'waybill_sh': '实际运单_上海', 'waybill_cd': '实际运单_成都', 'waybill_bj': '实际运单_北京', 'waybill_gz': '实际运单_广州', 'waybill_xa': '实际运单_西安', 'waybill_wh': '实际运单_武汉', 'waybill_sy': '实际运单_沈阳', 'waybill_zhidiao': '预测运单_指调',
                  'waybill_sh_zhidiao': '预测运单_上海_指调', 'waybill_cd_zhidiao': '预测运单_成都_指调', 'waybill_bj_zhidiao': '预测运单_北京_指调',
                  'waybill_sy_zhidiao': '预测运单_沈阳_指调', 'waybill_xa_zhidiao': '预测运单_西安_指调', 'waybill_wh_zhidiao': '预测运单_武汉_指调',
                  'waybill_gz_zhidiao': '预测运单_广州_指调', 'waybill_sq': '预测运单_宿迁', 'waybill_dt': '预测运单_大同'}


zkf_hotline = {'B2B-TC索赔函创建不及时': 3, '医药-TC索赔函创建不及时': 3, '发车积压1_2天': 2, '发车积压3_4天': 2, '外单C-TC索赔函创建不及时': 3, '妥投量': 2, '客户原因预约妥投再投': 2, '拒收量': 2, '拣运_漏封车': 3, '未完美时效单量_供应链完美': 1, '未完美时效单量_快快完美': 2, '生鲜分拣发货准时率': 5, '生鲜终端4H妥投及时率': 3, '生鲜零售promise全程履约率': 3, '自营C-TC索赔函创建不及时': 3, '预测运单': 1}
sq_hotline = {'B2B-TC索赔函创建不及时': 3, '分拣实际出勤': 1, '分拣积压3_4天': 3, '医药-TC索赔函创建不及时': 5, '发车积压3_4天': 1, '外单C-TC索赔函创建不及时': 2, '妥投量': 2, '客户原因预约妥投再投': 1, '客户原因预约揽收再取': 1, '拣运_人工集包错误': 2, '拣运_快件错码': 2, '拣运_漏封车': 2, '暂停时长4_12h': 1, '暂停时长小于4h': 1, '未完美时效单量_供应链完美': 1, '生鲜终端4H妥投及时率': 4, '生鲜零售promise全程履约率': 4, '终端_未核对匹配货物与系统信息量': 2, '自营C-TC索赔函创建不及时': 2, '预测运单': 1}
dt_hotline = {'B2B-TC索赔函创建不及时': 2, '仓内历史出勤': 1, '分拣实际出勤': 1, '医药-TC索赔函创建不及时': 3, '发车积压1_2天': 2, '发车积压3_4天': 2, '外单C-TC索赔函创建不及时': 2, '妥投量': 2, '客户原因预约妥投再投': 1, '客户原因预约揽收再取': 1, '拣运_人工集包错误': 2, '拣运_快件错码': 2, '拣运_漏封车': 2, '揽收环节取消': 1, '暂停时长4_12h': 1, '暂停时长小于4h': 1, '未完美时效单量_供应链完美': 1, '未完美时效单量_快快完美': 2, '生鲜终端4H妥投及时率': 4, '生鲜零售promise全程履约率': 3, '自营C-TC索赔函创建不及时': 3, '预测运单': 1}

zkf_online = {'B2B-TC索赔函创建不及时': 2, '医药-TC索赔函创建不及时': 3, '外单C-TC索赔函创建不及时': 3, '拣运_人工集包错误': 4, '拣运_快件错码': 5, '生鲜终端4H妥投及时率': 2, '终端_未核对匹配货物与系统信息量': 5, '自提上架量': 3, '自营C-TC索赔函创建不及时': 3, '预测运单': 1}
sq_online = {'B2B-TC索赔函创建不及时': 3, '医药-TC索赔函创建不及时': 3, '外单C-TC索赔函创建不及时': 4, '妥投量': 2, '客户原因预约妥投再投': 1, '拒收量': 2, '拣运_快件错码': 4, '拣运_漏封车': 3, '未完美时效单量_供应链完美': 1, '未完美时效单量_快快完美': 1, '生鲜分拣发货准时率': 5, '生鲜终端4H妥投及时率': 3, '生鲜零售promise全程履约率': 5, '自营C-TC索赔函创建不及时': 3, '预测运单': 1}
dt_online = {'B2B-TC索赔函创建不及时': 2, '中转丢失质控': 1, '医药-TC索赔函创建不及时': 2, '外单C-TC索赔函创建不及时': 4, '妥投量': 1, '客户原因预约妥投再投': 1, '拒收量': 2, '拣运_人工集包错误': 3, '拣运_快件错码': 2, '拣运_漏封车': 2, '未完美时效单量_供应链完美': 1, '未完美时效单量_快快完美': 1, '生鲜分拣发货准时率': 2, '生鲜终端4H妥投及时率': 2, '生鲜零售promise全程履约率': 3, '目的丢失质控': 1, '自营C-TC索赔函创建不及时': 2, '预测运单': 2}

causal_dict = {'bc电话_众客服': zkf_hotline,
               'bc电话_宿迁': sq_hotline,
               'bc电话_大同': dt_hotline,
               'bc在线_众客服': zkf_online,
               'bc在线_宿迁': sq_online,
               'bc在线_大同': dt_online,
               }


center_region_map  = {'宿迁': ['华东', '华南', '东北'], '大同': ['华北', '华中', '西南', '西北'], '众客服':  ['华东', '华南', '东北'] + ['华北', '华中', '西南', '西北']}

promotions = [
    {"name": "年货节", "start_date": "2022-12-29", "end_date": "2023-01-16"},
    {"name": "妇女节", "start_date": "2023-03-07", "end_date": "2023-03-08"},
    {"name": "618大促", "start_date": "2023-05-23", "end_date": "2023-06-21"},
    {"name": "99大促", "start_date": "2023-09-06", "end_date": "2023-09-12"},
    {"name": "双11", "start_date": "2023-10-20", "end_date": "2023-11-15"},
    {"name": "双12", "start_date": "2023-12-10", "end_date": "2023-12-13"},
    {"name": "年货节", "start_date": "2024-01-18", "end_date": "2024-02-08"},
    {"name": "618大促", "start_date": "2024-05-23", "end_date": "2024-06-18"},
    {"name": "24双11", "start_date": "2024-10-14", "end_date": "2024-11-11"},
    {"name": "24双12", "start_date": "2024-12-07", "end_date": "2024-12-12"},
    {"name": "24年开学季", "start_date": "2024-08-19", "end_date": "2024-09-01"},
    {"name": "年货节", "start_date": "2024-12-24", "end_date": "2025-02-04"},
    {"name": "25年618", "start_date": "2025-05-14", "end_date": "2025-06-20"},
    {"name": "25开学季", "start_date": "2025-08-23", "end_date": "2025-08-31"},
    {"name": "25年月黑风高", "start_date": "2025-10-09", "end_date": "2025-10-09"},
    {"name": "25年双11", "start_date": "2025-10-13", "end_date": "2025-11-11"},
    {"name": "25年双12", "start_date": "2025-12-06", "end_date": "2025-12-12"},
]

holidays = [
    {"name": "元旦", "start_date": "2022-12-31", "end_date": "2023-01-02"},
    {"name": "春节", "start_date": "2023-01-21", "end_date": "2023-01-27"},
    {"name": "情人节", "start_date": "2023-02-14", "end_date": "2023-02-14"},
    {"name": "清明节", "start_date": "2023-04-05", "end_date": "2023-04-05"},
    {"name": "劳动节", "start_date": "2023-04-29", "end_date": "2023-05-03"},
    {"name": "端午节", "start_date": "2023-06-22", "end_date": "2023-06-24"},
    {"name": "中秋&国庆", "start_date": "2023-09-29", "end_date": "2023-10-06"},  # 2023年中秋与国庆重合
    {"name": "春节", "start_date": "2024-02-09", "end_date": "2024-02-15"},
    {"name": "情人节", "start_date": "2024-02-14", "end_date": "2024-02-14"},
    {"name": "妇女节", "start_date": "2024-03-08", "end_date": "2024-03-08"},
    {"name": "清明节", "start_date": "2024-04-04", "end_date": "2024-04-06"},
    {"name": "劳动节", "start_date": "2024-05-01", "end_date": "2024-05-05"},
    {"name": "端午节", "start_date": "2024-06-08", "end_date": "2024-06-10"},
    {"name": "中秋节", "start_date": "2024-09-15", "end_date": "2024-09-17"},
    {"name": "国庆节", "start_date": "2024-10-01", "end_date": "2024-10-07"},
    {"name": "元旦", "start_date": "2025-01-01", "end_date": "2025-01-01"},
    {"name": "春节", "start_date": "2025-01-28", "end_date": "2025-02-04"},
    {"name": "清明节", "start_date": "2025-04-04", "end_date": "2025-04-06"},
    {"name": "劳动节", "start_date": "2025-05-01", "end_date": "2025-05-05"},
    {"name": "端午节", "start_date": "2025-05-31", "end_date": "2025-06-02"},
    {"name": "国庆节", "start_date": "2025-10-01", "end_date": "2025-10-08"},
]

class SavePath:
    # 新闻存储路径
    news_md_path = r"/Users/zhitonghui1/PycharmProjects/sep/data/news_summary"
