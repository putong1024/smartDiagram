package com.smartdiagram.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("chart_template")
public class ChartTemplate {
    @TableId(type = IdType.AUTO)
    private Long id;

    private String name;

    private String chartType;

    private String description;

    private String sourceData;

    private String thumbnailUrl;

    private Integer useCount;

    private Integer status;

    private Long createdBy;

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;
}
