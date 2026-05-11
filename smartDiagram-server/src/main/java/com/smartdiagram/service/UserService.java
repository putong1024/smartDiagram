package com.smartdiagram.service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.smartdiagram.entity.User;
import com.smartdiagram.mapper.UserMapper;
import org.springframework.stereotype.Service;

@Service
public class UserService extends ServiceImpl<UserMapper, User> {
}
