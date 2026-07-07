<template>
  <article class="camera-panel">
    <div class="panel-heading">
      <div>
        <h2>摄像头与 YOLO 识别</h2>
        <p>本地照片：{{ camera.fileName }}</p>
      </div>
      <span class="badge">{{ camera.status }}</span>
    </div>

    <div class="camera-feed" aria-label="模拟摄像头画面">
      <div class="camera-room">
        <div class="wall-art"></div>
        <div class="door-shape"></div>
        <div class="person-shape"></div>
        <div class="lamp-shape"></div>
        <div class="sofa-shape"></div>
      </div>
      <div class="detection-box person">person {{ confidence('person') }}</div>
      <div class="detection-box lamp">lamp {{ confidence('lamp') }}</div>
    </div>

    <div class="recognition-row">
      <div>
        <strong>{{ camera.faceResult }}</strong>
        <span>识别结果将控制门禁开关</span>
      </div>
      <button class="small-btn" type="button" @click="$emit('lamp-detected')">检测灯泡亮灯</button>
    </div>
  </article>
</template>

<script setup>
const props = defineProps({
  camera: { type: Object, required: true }
})

defineEmits(['lamp-detected'])

function confidence(label) {
  const item = props.camera.detections.find((detection) => detection.label === label)
  return item ? item.confidence.toFixed(2) : '--'
}
</script>
