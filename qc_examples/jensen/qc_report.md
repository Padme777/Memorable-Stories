# QC report: Jensen Huang v21 (published)

**4 pass, 1 warn, 5 fail**

| | Check | Value | Target | Note |
|---|---|---|---|---|
| FAIL | Length | 73.0s | 35-50s for Shorts | shorter videos finish more often |
| WARN | Resolution | 720x1280 @ 30fps | 1080x1920, 30fps | 720p works but looks soft on big phones |
| PASS | Sound in the first 0.12s | -17 dBFS | louder than -40 dBFS |  |
| FAIL | Integrated loudness | -17.5 LUFS | -14 LUFS (+-2) |  |
| FAIL | True peak | -0.4 dBTP | <= -1 dBTP |  |
| PASS | First visible motion | 0.1s | <= 0.5s |  |
| FAIL | Longest near-static stretch | 2.0s at 70.8s | < 2s | nothing moving = attention drops |
| PASS | Static ending | 0.0s | <= 1s |  |
| FAIL | Loop seam (first vs last frame) | 24.6 | < 12 (lower = smoother loop) | the last frame should flow into the first |
| PASS | Hard cuts | 31 cuts, longest shot 5.4s | a new visual every 1.5-2.5s, no shot > 6s | motion inside long shots counts too - see static check |

## Activity per second (0 = frozen)

```
  0s ######## 2.1
  1s ########## 2.5
  2s ################### 4.9
  3s ############ 3.2
  4s ########################## 6.7
  5s ########## 2.6
  6s ##### 1.3
  7s ## 0.5
  8s ################ 4.1
  9s ############################################################ 23.6
 10s #### 1.1
 11s ######################## 6.1
 12s ########## 2.6
 13s ################ 4.1
 14s ########## 2.6
 15s ########################################## 10.7
 16s ################ 4.1
 17s ########## 2.5
 18s ########## 2.6
 19s ########### 2.9
 20s ############## 3.5
 21s ##### 1.3
 22s ########### 2.9
 23s ########## 2.6
 24s ################### 4.8
 25s ################ 4.1
 26s ############################################################ 17.9
 27s ###### 1.6
 28s ################ 4.2
 29s ############### 3.8
 30s ############################################################ 21.3
 31s ####### 1.8
 32s ############# 3.3
 33s ############### 3.8
 34s ################ 4.2
 35s ### 0.8
 36s ########## 2.6
 37s ########## 2.7
 38s ############################################################ 16.6
 39s ########### 2.9
 40s ##### 1.4
 41s ################### 4.8
 42s ####################### 5.8
 43s ###################### 5.7
 44s ############# 3.3
 45s ####### 1.9
 46s ################# 4.3
 47s ###### 1.7
 48s ########### 2.8
 49s ### 0.9
 50s ###### 1.7
 51s ######### 2.4
 52s ###### 1.5
 53s ###### 1.6
 54s ###### 1.6
 55s ############################################################ 19.3
 56s ######### 2.3
 57s ########### 2.8
 58s ###### 1.5
 59s ############################################################ 16.4
 60s ###### 1.6
 61s ## 0.7
 62s ##################################### 9.3
 63s ################################## 8.7
 64s ####### 1.9
 65s ## 0.7
 66s ######## 2.1
 67s # 0.4
 68s ######################################### 10.3
 69s ######################################################## 14.1
 70s ########## 2.7
 71s ## 0.6
```

## Manual checks (look at hook_sheet.png)

- [ ] The full hook line is readable by 0.5s
- [ ] Caption letters >= 5% of frame height
- [ ] No text in the bottom 20% or right 15% (platform buttons)
- [ ] Name/payoff is held until the last 5-8s (or the structure is deliberately different)
- [ ] Every fact on screen is in the source list
- [ ] Custom cover exported
