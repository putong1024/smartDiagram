package com.smartdiagram.service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.smartdiagram.entity.UserChart;
import com.smartdiagram.mapper.UserChartMapper;
import org.springframework.stereotype.Service;

@Service
public class UserChartService extends ServiceImpl<UserChartMapper, UserChart> {
}
