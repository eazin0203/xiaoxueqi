import { createRouter, createWebHashHistory } from 'vue-router'
import OverviewView from '../views/OverviewView.vue'
import SecurityView from '../views/SecurityView.vue'
import ClimateView from '../views/ClimateView.vue'
import HistoryView from '../views/HistoryView.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {
      path: '/',
      name: 'overview',
      component: OverviewView,
      meta: { title: '家庭实时监测与远程控制' }
    },
    {
      path: '/security',
      name: 'security',
      component: SecurityView,
      meta: { title: '门禁与授权人员管理' }
    },
    {
      path: '/climate',
      name: 'climate',
      component: ClimateView,
      meta: { title: '温控与远程设备控制' }
    },
    {
      path: '/history',
      name: 'history',
      component: HistoryView,
      meta: { title: '历史数据统计与查询' }
    }
  ]
})

export default router
