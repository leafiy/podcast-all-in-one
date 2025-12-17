<template>
  <div class="container mx-auto px-4 py-8 max-w-4xl">
    <h1 class="text-3xl font-bold mb-8">Podcast All-in-One</h1>

    <!-- 创建新 Podcast -->
    <Card class="p-6 mb-8">
      <h2 class="text-xl font-semibold mb-4">创建新 Podcast</h2>
      <div class="space-y-4">
        <div>
          <label class="block text-sm font-medium mb-2">标题</label>
          <Input v-model="newPodcast.title" placeholder="输入 Podcast 标题" />
        </div>
        <div>
          <label class="block text-sm font-medium mb-2">内容</label>
          <Textarea
            v-model="newPodcast.content"
            placeholder="输入 Podcast 内容..."
            rows="10"
          />
        </div>
        <div class="flex gap-2">
          <Button @click="createPodcast" :disabled="loading">
            {{ loading ? '创建中...' : '创建 Podcast' }}
          </Button>
          <Button
            v-if="currentPodcast"
            variant="outline"
            @click="generateTitle"
            :disabled="loading"
          >
            自动生成标题
          </Button>
        </div>
      </div>
    </Card>

    <!-- 当前 Podcast 操作 -->
    <Card v-if="currentPodcast" class="p-6 mb-8">
      <h2 class="text-xl font-semibold mb-4">当前 Podcast</h2>
      <div class="space-y-4">
        <div>
          <h3 class="font-medium mb-2">标题：{{ currentPodcast.title }}</h3>
          <p class="text-sm text-gray-600 mb-4">{{ currentPodcast.content.substring(0, 200) }}...</p>
        </div>

        <div class="flex gap-2 flex-wrap">
          <Button @click="generateScript" :disabled="loading">
            {{ loading ? '生成中...' : '生成脚本' }}
          </Button>
          <Button variant="outline" @click="generateSummary" :disabled="loading">
            生成摘要
          </Button>
          <Button variant="outline" @click="generateTitle" :disabled="loading">
            重新生成标题
          </Button>
        </div>

        <!-- 脚本预览 -->
        <div v-if="currentPodcast.script" class="mt-4">
          <h4 class="font-medium mb-2">生成的脚本：</h4>
          <div class="bg-gray-50 p-4 rounded-md">
            <pre class="whitespace-pre-wrap text-sm">{{ currentPodcast.script }}</pre>
          </div>
        </div>

        <!-- 摘要预览 -->
        <div v-if="currentPodcast.summary" class="mt-4">
          <h4 class="font-medium mb-2">摘要：</h4>
          <p class="text-sm text-gray-700">{{ currentPodcast.summary }}</p>
        </div>
      </div>
    </Card>

    <!-- Podcast 列表 -->
    <Card class="p-6">
      <h2 class="text-xl font-semibold mb-4">所有 Podcast</h2>
      <div v-if="podcasts.length === 0" class="text-center text-gray-500 py-8">
        暂无 Podcast，创建第一个吧！
      </div>
      <div v-else class="space-y-4">
        <div
          v-for="podcast in podcasts"
          :key="podcast.id"
          class="border rounded-lg p-4 hover:bg-gray-50 cursor-pointer"
          @click="selectPodcast(podcast)"
        >
          <h3 class="font-medium">{{ podcast.title }}</h3>
          <p class="text-sm text-gray-600 mt-1">
            {{ podcast.content.substring(0, 100) }}...
          </p>
          <p class="text-xs text-gray-400 mt-2">
            {{ new Date(podcast.created_at).toLocaleString('zh-CN') }}
          </p>
        </div>
      </div>
    </Card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { podcastApi, type Podcast, type CreatePodcastRequest } from '@/lib/api'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Textarea from '@/components/ui/Textarea.vue'

const podcasts = ref<Podcast[]>([])
const currentPodcast = ref<Podcast | null>(null)
const loading = ref(false)

const newPodcast = ref<CreatePodcastRequest>({
  title: '',
  content: '',
})

const loadPodcasts = async () => {
  try {
    podcasts.value = await podcastApi.list()
  } catch (error) {
    console.error('加载 Podcast 列表失败:', error)
  }
}

const createPodcast = async () => {
  if (!newPodcast.value.title || !newPodcast.value.content) {
    alert('请填写标题和内容')
    return
  }

  loading.value = true
  try {
    const podcast = await podcastApi.create(newPodcast.value)
    podcasts.value.unshift(podcast)
    currentPodcast.value = podcast
    newPodcast.value = { title: '', content: '' }
  } catch (error) {
    console.error('创建 Podcast 失败:', error)
    alert('创建失败，请检查配置')
  } finally {
    loading.value = false
  }
}

const selectPodcast = async (podcast: Podcast) => {
  try {
    currentPodcast.value = await podcastApi.get(podcast.id)
  } catch (error) {
    console.error('加载 Podcast 失败:', error)
  }
}

const generateScript = async () => {
  if (!currentPodcast.value) return

  loading.value = true
  try {
    const result = await podcastApi.generateScript(currentPodcast.value.id)
    if (result.success && currentPodcast.value) {
      currentPodcast.value.script = result.script
      await loadPodcasts()
    }
  } catch (error) {
    console.error('生成脚本失败:', error)
    alert('生成脚本失败，请检查 LLM 配置')
  } finally {
    loading.value = false
  }
}

const generateSummary = async () => {
  if (!currentPodcast.value) return

  loading.value = true
  try {
    const result = await podcastApi.generateSummary(currentPodcast.value.id)
    if (result.success && currentPodcast.value) {
      currentPodcast.value.summary = result.summary
      await loadPodcasts()
    }
  } catch (error) {
    console.error('生成摘要失败:', error)
    alert('生成摘要失败，请检查 LLM 配置')
  } finally {
    loading.value = false
  }
}

const generateTitle = async () => {
  if (!currentPodcast.value) return

  loading.value = true
  try {
    const result = await podcastApi.generateTitle(currentPodcast.value.id)
    if (result.success && currentPodcast.value) {
      currentPodcast.value.title = result.title
      newPodcast.value.title = result.title
      await loadPodcasts()
    }
  } catch (error) {
    console.error('生成标题失败:', error)
    alert('生成标题失败，请检查 LLM 配置')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadPodcasts()
})
</script>
