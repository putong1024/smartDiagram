package com.smartdiagram.service;

import com.smartdiagram.common.BusinessException;
import com.smartdiagram.dto.response.ChartGenerateResponse;
import com.smartdiagram.entity.ChartTemplate;
import com.smartdiagram.entity.UserChart;
import com.smartdiagram.mapper.ChartGenerationLogMapper;
import com.smartdiagram.support.render.RenderExecutor;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.LinkedHashMap;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class ChartGenerationServiceTest {

    @Mock
    private UserChartService userChartService;
    @Mock
    private ChartTemplateService chartTemplateService;
    @Mock
    private ChartGenerationLogMapper chartGenerationLogMapper;
    @Mock
    private RenderExecutor renderExecutor;

    private ChartGenerationService service;

    @BeforeEach
    void setUp() {
        service = new ChartGenerationService(
                userChartService, chartTemplateService,
                chartGenerationLogMapper, renderExecutor
        );
    }

    @Test
    void generateEr_shouldBuildIrAndRender() {
        Map<String, Object> irData = new LinkedHashMap<>();
        irData.put("type", "er");
        when(renderExecutor.buildIrData(eq("er"), anyString(), isNull()))
                .thenReturn(irData);
        when(renderExecutor.renderSvg(irData, "bw"))
                .thenReturn("<svg>er-diagram</svg>");

        ChartGenerateResponse response = service.generateChart(1L, "er", "CREATE TABLE test (id INT);", null, "127.0.0.1");

        assertNotNull(response);
        assertTrue(response.svgUrl().startsWith("data:image/svg+xml;base64,"));

        ArgumentCaptor<UserChart> captor = ArgumentCaptor.forClass(UserChart.class);
        verify(userChartService).save(captor.capture());
        UserChart saved = captor.getValue();
        assertEquals(1L, saved.getUserId());
        assertEquals("er", saved.getChartType());
        assertEquals("ER Diagram", saved.getTitle());
    }

    @Test
    void generateChart_withTemplate_shouldIncrementUseCount() {
        ChartTemplate template = new ChartTemplate();
        template.setId(10L);
        template.setName("My Template");
        template.setUseCount(5);
        when(chartTemplateService.getById(10L)).thenReturn(template);

        Map<String, Object> irData = new LinkedHashMap<>();
        when(renderExecutor.buildIrData(anyString(), anyString(), eq(10L)))
                .thenReturn(irData);
        when(renderExecutor.renderSvg(irData, "bw"))
                .thenReturn("<svg/>");

        ChartGenerateResponse response = service.generateChart(2L, "flow", "start -> end", 10L, "10.0.0.1");

        assertEquals("My Template", response.title());
        assertEquals(6, template.getUseCount().intValue());
        verify(chartTemplateService).updateById(template);
    }

    @Test
    void generateChart_blankInput_shouldNotFail() {
        Map<String, Object> irData = new LinkedHashMap<>();
        when(renderExecutor.buildIrData(anyString(), anyString(), isNull()))
                .thenReturn(irData);
        when(renderExecutor.renderSvg(irData, "bw"))
                .thenReturn("<svg/>");

        ChartGenerateResponse response = service.generateChart(3L, "class", "", null, "::1");

        assertNotNull(response);
        assertEquals("Class Diagram", response.title());
    }

    @Test
    void generateChart_whenRenderFails_shouldThrowAndLog() {
        Map<String, Object> irData = new LinkedHashMap<>();
        when(renderExecutor.buildIrData(anyString(), anyString(), isNull()))
                .thenReturn(irData);
        when(renderExecutor.renderSvg(irData, "bw"))
                .thenThrow(new BusinessException(500, "Python error"));

        BusinessException ex = assertThrows(BusinessException.class,
                () -> service.generateChart(1L, "er", "bad input", null, "1.2.3.4"));

        assertTrue(ex.getMessage().contains("Python error"));
        verify(chartGenerationLogMapper).insert(argThat(log ->
                "fail".equals(log.getStatus()) && log.getErrorMsg().contains("Python error")
        ));
    }
}
