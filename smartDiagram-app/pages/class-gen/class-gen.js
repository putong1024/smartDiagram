const chartService = require('../../services/charts')

Page({
  data: {
    input: '',
    loading: false,
    templateId: null,
    exampleCode: `public class User {
    private Long id;
    private String name;
    private String email;

    public String getName() {
        return name;
    }
    public void setName(String name) {
        this.name = name;
    }
}

public interface UserService {
    User findById(Long id);
    void createUser(User user);
}

public class UserServiceImpl implements UserService {
    public User findById(Long id) { return null; }
    public void createUser(User user) {}
}`,
  },

  onLoad(options) {
    if (options.input) {
      this.setData({ input: decodeURIComponent(options.input) })
    }
    if (options.templateId) {
      this.setData({ templateId: parseInt(options.templateId, 10) })
    }
  },

  onInput(event) {
    this.setData({ input: event.detail.value })
  },

  insertExample() {
    this.setData({ input: this.data.exampleCode })
  },

  async generate() {
    const input = this.data.input.trim()
    if (!input) {
      wx.showToast({ title: '请输入 Java 代码', icon: 'none' })
      return
    }

    const token = wx.getStorageSync('token')
    if (!token) {
      wx.showModal({
        title: '未登录',
        content: '请先登录后再生成图表',
        success: (res) => {
          if (res.confirm) { wx.switchTab({ url: '/pages/user/index' }) }
        },
      })
      return
    }

    this.setData({ loading: true })
    try {
      const result = await chartService.generateClass(input, this.data.templateId)
      if (result && result.id) {
        wx.navigateTo({ url: `/pages/charts/preview?id=${result.id}` })
      } else {
        wx.showToast({ title: '生成失败，请重试', icon: 'none' })
      }
    } catch (error) {
      wx.showToast({ title: error.message || '生成失败', icon: 'none' })
    } finally {
      this.setData({ loading: false })
    }
  },

  onShareAppMessage() {
    return {
      title: '绘小智 - 代码转类图',
      path: '/pages/class-gen/class-gen',
    }
  },
})
