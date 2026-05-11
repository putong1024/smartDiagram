package com.smartdiagram.service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.smartdiagram.entity.AdminUser;
import com.smartdiagram.mapper.AdminUserMapper;
import org.springframework.stereotype.Service;

@Service
public class AdminUserService extends ServiceImpl<AdminUserMapper, AdminUser> {
}
