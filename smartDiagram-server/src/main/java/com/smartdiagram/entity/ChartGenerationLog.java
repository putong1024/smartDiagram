package com.smartdiagram.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("chart_generation_log")
public class ChartGenerationLog {
    @TableId(type = IdType.AUTO)
    private Long id;

    private Long userId;

    private String chartType;

    private String inputSummary;

    private Integer durationMs;

    private String status;

    private String errorMsg;

    private String ipAddress;

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdAt;
}
