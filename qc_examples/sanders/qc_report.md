# QC report: Colonel Sanders (unpublished)

**8 pass, 2 warn, 0 fail**

| | Check | Value | Target | Note |
|---|---|---|---|---|
| WARN | Length | 54.2s | 35-50s for Shorts | shorter videos finish more often |
| WARN | Resolution | 720x1280 @ 30fps | 1080x1920, 30fps | 720p works but looks soft on big phones |
| PASS | Sound in the first 0.12s | -18 dBFS | louder than -40 dBFS |  |
| PASS | Integrated loudness | -14.5 LUFS | -14 LUFS (+-2) |  |
| PASS | True peak | -1.4 dBTP | <= -1 dBTP |  |
| PASS | First visible motion | 0.1s | <= 0.5s |  |
| PASS | Longest near-static stretch | 0.0s | < 2s | nothing moving = attention drops |
| PASS | Static ending | 0.0s | <= 1s |  |
| PASS | Loop seam (first vs last frame) | 4.5 | < 12 (lower = smoother loop) |  |
| PASS | Hard cuts | 21 cuts, longest shot 5.2s | a new visual every 1.5-2.5s, no shot > 6s | motion inside long shots counts too - see static check |

## Activity per second (0 = frozen)

```
  0s ##################### 5.4
  1s ################################## 8.5
  2s ################################ 8.0
  3s ######################### 6.4
  4s ############### 3.9
  5s ####### 1.8
  6s ################### 4.9
  7s ########## 2.5
  8s ######## 2.1
  9s ###################################### 9.6
 10s ############### 3.9
 11s ############## 3.7
 12s ################# 4.3
 13s ########################## 6.5
 14s ###### 1.6
 15s ####### 2.0
 16s ################ 4.2
 17s ########## 2.7
 18s #################### 5.2
 19s ############################# 7.3
 20s ######### 2.3
 21s ############## 3.6
 22s ###################### 5.7
 23s ###### 1.7
 24s ########## 2.6
 25s ############################### 7.8
 26s ######### 2.3
 27s ###### 1.5
 28s ######## 2.1
 29s ############################### 8.0
 30s ################################ 8.2
 31s ####################################### 9.9
 32s ##################################### 9.3
 33s ###################################### 9.5
 34s ###################### 5.7
 35s ############ 3.0
 36s ######### 2.5
 37s ################# 4.5
 38s ##################### 5.3
 39s ###### 1.7
 40s ##### 1.3
 41s ######### 2.4
 42s ######## 2.1
 43s ######################## 6.0
 44s ################## 4.5
 45s ################### 4.8
 46s ##################################### 9.4
 47s ##### 1.4
 48s ###################### 5.6
 49s ### 0.8
 50s ############# 3.3
 51s ################### 5.0
 52s ######## 2.1
 53s ##################################### 9.3
```

## Manual checks (look at hook_sheet.png)

- [ ] The full hook line is readable by 0.5s
- [ ] Caption letters >= 5% of frame height
- [ ] No text in the bottom 20% or right 15% (platform buttons)
- [ ] Name/payoff is held until the last 5-8s (or the structure is deliberately different)
- [ ] Every fact on screen is in the source list
- [ ] Custom cover exported
