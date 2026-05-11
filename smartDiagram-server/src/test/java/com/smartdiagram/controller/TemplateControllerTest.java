package com.smartdiagram.controller;

import com.smartdiagram.common.BusinessException;
import com.smartdiagram.common.Result;
import com.smartdiagram.entity.ChartTemplate;
import com.smartdiagram.service.ChartTemplateService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class TemplateControllerTest {

    @Mock
    private ChartTemplateService chartTemplateService;

    private TemplateController controller;

    @BeforeEach
    void setUp() {
        controller = new TemplateController(chartTemplateService);
    }

    @Test
    void list_shouldReturnTemplates() {
        ChartTemplate t1 = new ChartTemplate();
        t1.setId(1L);
        t1.setName("ER 1");
        t1.setChartType("er");

        when(chartTemplateService.lambdaQuery()).thenReturn(
                mockQueryChain(List.of(t1))
        );

        Result<List<ChartTemplate>> result = controller.list(null, null);

        assertTrue(result.isSuccess());
        assertEquals(1, result.getData().size());
        assertEquals("ER 1", result.getData().get(0).getName());
    }

    @Test
    void detail_existingId_shouldReturnTemplate() {
        ChartTemplate template = new ChartTemplate();
        template.setId(5L);
        template.setName("Test Template");
        template.setChartType("flow");
        template.setStatus(1);
        when(chartTemplateService.getById(5L)).thenReturn(template);

        Result<ChartTemplate> result = controller.detail(5L);
        assertEquals("Test Template", result.getData().getName());
    }

    @Test
    void detail_missingId_shouldThrow404() {
        when(chartTemplateService.getById(999L)).thenReturn(null);

        assertThrows(BusinessException.class, () -> controller.detail(999L));
    }

    @Test
    void detail_disabledTemplate_shouldThrow404() {
        ChartTemplate template = new ChartTemplate();
        template.setId(3L);
        template.setStatus(2);
        when(chartTemplateService.getById(3L)).thenReturn(template);

        assertThrows(BusinessException.class, () -> controller.detail(3L));
    }

    @SuppressWarnings("unchecked")
    private com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<ChartTemplate> mockQueryChain(
            List<ChartTemplate> resultList
    ) {
        var wrapper = mock(com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper.class);
        when(chartTemplateService.lambdaQuery()).thenReturn(wrapper);
        when(wrapper.eq(anyBoolean(), any(), any())).thenReturn(wrapper);
        when(wrapper.eq(any(), any())).thenReturn(wrapper);
        when(wrapper.and(any())).thenReturn(wrapper);
        when(wrapper.like(any(), any())).thenReturn(wrapper);
        when(wrapper.or()).thenReturn(wrapper);
        when(wrapper.orderByDesc(any())).thenReturn(wrapper);
        when(wrapper.list()).thenReturn(resultList);
        return wrapper;
    }
}
