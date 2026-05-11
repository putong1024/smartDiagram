package com.smartdiagram.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.smartdiagram.entity.User;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface UserMapper extends BaseMapper<User> {
}
