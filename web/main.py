import pygame
import random
import json
import os
import sys
import asyncio




# 網頁版：瀏覽器冇本地檔案系統，排行榜寫入改為丟棄（避免遊戲結束時 crash）
import io
_real_open = open
def open(path, mode='r', *args, **kwargs):
    if 'leaderboard.json' in str(path) and any(c in mode for c in 'wa+'):
        return io.StringIO()
    return _real_open(path, mode, *args, **kwargs)


pygame.init() # 初始功能




# window size
screen_width = 720
screen_height = 480
screen = pygame.display.set_mode((screen_width, screen_height))
fps = pygame.time.Clock()




# font
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 28)
bg_font = pygame.font.Font(None, 250)
titleFont = pygame.font.Font(None, 32)




# load resources
if getattr(sys, 'frozen', False):
    BASE = sys._MEIPASS
else:
    BASE = os.path.dirname(os.path.abspath(__file__))


apple_img = pygame.image.load(os.path.join(BASE, "apple.png"))
apple_img = pygame.transform.scale(apple_img, (20, 20))
worm_img = pygame.image.load(os.path.join(BASE, "worm.png"))
qr_img = pygame.image.load(os.path.join(BASE, "qr_code.png"))
qr_img = pygame.transform.scale(qr_img, (100, 100))
point_sound = pygame.mixer.Sound(os.path.join(BASE, "point.ogg"))
background = pygame.image.load(os.path.join(BASE, "background.png"))
background = pygame.transform.scale(background, (screen_width, screen_height))




# 插入排序




def save_score(name, score):
   file_path = "leaderboard.json"
   if os.path.exists(file_path):
       try:
           with open(file_path, "r") as f:
               data = json.load(f)
       except:
           data = []
   else:
       data = []




   data.append({"name": name, "score": score})




   n = len(data)
   for i in range(1, n):
       key = data[i]
       j = i - 1
       while j >= 0 and data[j]["score"] < key["score"]:
           data[j + 1] = data[j]
           j = j - 1
       data[j + 1] = key




   with open(file_path, "w") as f:
       json.dump(data[:10], f)   # 只儲存前 10 名








def load_leaderboard():
   if os.path.exists("leaderboard.json"):
       try:
           with open("leaderboard.json", "r") as f:
               return json.load(f)   # 轉換成 Python 數據
       except:
           return []   # 檔案內容有問題就回傳空陣列
   return []   # 檔案不存在就回傳空陣列




# 有效性檢驗




def start_panel(game_state, player_name, speed, running):
   screen.fill((0, 0, 0))
   screen.blit(qr_img, (10, 10))
   title = titleFont.render("Snake Game", True, (0, 255, 0))
   screen.blit(title, (screen_width // 2 - title.get_width() // 2, 100))




   input_box = pygame.Rect(260, 220, 200, 32)
   pygame.draw.rect(screen, (255, 255, 255), input_box, 2)
   name_text = font.render(player_name, True, (255, 255, 255))
   screen.blit(name_text, (input_box.x + 5, input_box.y + 4))




   hint_text = font.render("Enter your name (max 8 chars):", True, (255, 255, 255))
   screen.blit(hint_text, (screen_width // 2 - hint_text.get_width() // 2, 180))

   # 速度
   speed_text = font.render("Speed: " + str(speed) + " (UP / DOWN)", True, (255, 255, 255))
   screen.blit(speed_text, (screen_width // 2 - speed_text.get_width() // 2, 270))




   btn_rect = pygame.Rect(310, 300, 100, 40)
   pygame.draw.rect(screen, (0, 255, 0), btn_rect)
   btn_text = font.render("Start", True, (0, 0, 0))
   screen.blit(btn_text, (btn_rect.x + 20, btn_rect.y + 8))




   for event in pygame.event.get():
       if event.type == pygame.QUIT:
           running = False
       elif event.type == pygame.KEYDOWN:
           if event.key == pygame.K_ESCAPE:
               running = False
           elif event.key == pygame.K_BACKSPACE:
               player_name = player_name[:-1]
           elif (event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER) and len(player_name.strip()) > 0:
               game_state = 'play'
           elif event.key == pygame.K_UP and speed < 60:
               speed += 10
           elif event.key == pygame.K_DOWN and speed > 10:
               speed -= 10
           elif len(player_name) < 8:
               player_name += event.unicode
       elif event.type == pygame.MOUSEBUTTONDOWN:
           if btn_rect.x <= event.pos[0] <= btn_rect.x + btn_rect.width and btn_rect.y <= event.pos[1] <= btn_rect.y + btn_rect.height and len(player_name.strip()) > 0:
               game_state = 'play'




   pygame.display.flip()
   return game_state, player_name, speed, running








def reset_game():
   global snake_head, snake_body, apple_x, apple_y, direction, change_to, score, scored_saved
   snake_head = [100, 100]
   snake_body = [[100, 100], [90, 100], [80, 100]]
   apple_x, apple_y = random.randrange(0, 710, 10), random.randrange(0, 470, 10)
   direction = change_to = 'RIGHT'
   score = 0
   scored_saved = False








# 初始化
reset_game()
game_state = "start"
player_name = ""
speed = 30
running = True




# 主迴圈
async def main():
   global running, game_state, player_name, snake_head, snake_body, apple_x, apple_y, direction, change_to, score, scored_saved, speed
   while running:
      if game_state == "start":
          game_state, player_name, speed, running = start_panel(game_state, player_name, speed, running)
          if game_state == "play":
              reset_game()
          fps.tick(30)
          await asyncio.sleep(0)
          continue




      elif game_state == "leaderboard":
          screen.fill((0, 0, 0))
          lb_title = titleFont.render("Top 10 Leaderboard", True, (0, 255, 0))
          screen.blit(lb_title, (screen_width // 2 - lb_title.get_width() // 2, 50))




          records = load_leaderboard()
          for i in range(len(records)):
              rec = records[i]
              rec_txt = small_font.render(f"{i + 1}. {rec['name']} - {rec['score']}", True, (255, 255, 255))
              screen.blit(rec_txt, (280, 100 + i * 30))




          hint = small_font.render("Press ESC to Menu", True, (255, 255, 255))
          screen.blit(hint, (screen_width // 2 - hint.get_width() // 2, 420))




          for event in pygame.event.get():
              if event.type == pygame.QUIT:
                  running = False
              if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                  game_state = "start"




          pygame.display.flip()
          fps.tick(30)
          await asyncio.sleep(0)
          continue




      screen.blit(background, (0, 0))




      # 巢式
      for event in pygame.event.get():
          if event.type == pygame.QUIT:
              running = False
          if event.type == pygame.KEYDOWN:
              if event.key == pygame.K_ESCAPE:
                  game_state = "start"
              if game_state == "end":
                  if event.key == pygame.K_SPACE:
                      reset_game()
                      game_state = "play"
                  if event.key == pygame.K_l:
                      game_state = "leaderboard"
              elif game_state == "play":
                  if event.key == pygame.K_RIGHT:
                      change_to = 'RIGHT'
                  if event.key == pygame.K_LEFT:
                      change_to = 'LEFT'
                  if event.key == pygame.K_UP:
                      change_to = 'UP'
                  if event.key == pygame.K_DOWN:
                      change_to = 'DOWN'




      if game_state == "play":
          # 防 180 度反轉
          if change_to == 'UP' and direction != 'DOWN':
              direction = 'UP'
          if change_to == 'DOWN' and direction != 'UP':
              direction = 'DOWN'
          if change_to == 'LEFT' and direction != 'RIGHT':
              direction = 'LEFT'
          if change_to == 'RIGHT' and direction != 'LEFT':
              direction = 'RIGHT'




          # 根據方向移動蛇頭
          if direction == 'UP':
              snake_head[1] -= 10
          elif direction == 'DOWN':
              snake_head[1] += 10
          elif direction == 'LEFT':
              snake_head[0] -= 10
          elif direction == 'RIGHT':
              snake_head[0] += 10




          # 將移動後頭部的新座標
          snake_body.insert(0, list(snake_head))




          # 邊界
          if snake_head[0] > 710 or snake_head[0] < 0 or snake_head[1] > 470 or snake_head[1] < 0:
              game_state = "end"




              # 蛇身碰撞
          for i in range(1, len(snake_body)):
              if snake_head == snake_body[i]:
                  game_state = "end"




          # 吃到食物
          if abs(snake_head[0] - apple_x) <= 10 and abs(snake_head[1] - apple_y) <= 10:
              score += 10
              point_sound.play()
              apple_x, apple_y = random.randrange(0, 710, 10), random.randrange(0, 470, 10)
          else:
              snake_body.pop()   # 移除陣列尾元素




      bg_text = bg_font.render(f"{score:02}", True, (50, 50, 50))
      screen.blit(bg_text, ((screen_width - bg_text.get_width()) // 2, 120))




      # 繪畫食物
      if apple_img:
          screen.blit(apple_img, (apple_x - 5, apple_y - 5))
      else:
          pygame.draw.rect(screen, (0, 255, 0), (apple_x, apple_y, 10, 10))




      for block in snake_body:
          screen.blit(worm_img, (block[0], block[1]))   



          # 防重複儲存
      if game_state == "end":
          if not scored_saved:
              save_score(player_name, score)
              scored_saved = True




          gameover_title = titleFont.render("Game Over!", True, (255, 0, 0))
          screen.blit(gameover_title, (screen_width // 2 - gameover_title.get_width() // 2, 120))




          score_text = font.render(f"Score: {score}", True, (255, 255, 255))
          screen.blit(score_text, (screen_width // 2 - score_text.get_width() // 2, 180))




          msgs = ["Press SPACE to Restart", "Press L for Leaderboard", "Press ESC for Menu"]
          for i in range(len(msgs)):
              m = msgs[i]
              txt = font.render(m, True, (255, 255, 255))
              screen.blit(txt, (screen_width // 2 - txt.get_width() // 2, 240 + i * 40))




      pygame.display.flip()
      fps.tick(speed)
      await asyncio.sleep(0)




   pygame.quit()

asyncio.run(main())