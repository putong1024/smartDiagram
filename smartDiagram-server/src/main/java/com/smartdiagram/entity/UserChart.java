package com.smartdiagram.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("user_chart")
public class UserChart {
    @TableId(type = IdType.AUTO)
    private Long id;

    private Long userId;

    private String title;

    private String chartType;

    private String sourceInput;

    private String irData;

    private String svgUrl;

    private String pngUrl;

    private String vsdxUrl;

    private String thumbnailUrl;

    private Long sourceTemplateId;

    private Integer status;

    private LocalDateTime deletedAt;

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;
}
