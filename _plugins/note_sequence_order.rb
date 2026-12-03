# frozen_string_literal: true

# Assign numeric note sequence before jekyll-paginate-v2 sorts the posts.
# Source Markdown and publication dates remain unchanged.
require "open3"
require "time"

# Use the last committed change to this particular source file, never checkout mtime.
module NoteUpdateTime
  def self.for_post(post, source)
    path = File.expand_path(post.path, source)
    stdout, status = Open3.capture2("git", "--literal-pathspecs", "-C", source, "log", "-1", "--format=%ct", "--", path, err: File::NULL)
    if status.success? && stdout.strip.match?(/\A\d+\z/)
      [Time.at(stdout.strip.to_i), "git"]
    else
      [post.date, "published"]
    end
  rescue Errno::ENOENT
    [post.date, "published"]
  end
end
Jekyll::Hooks.register :site, :post_read do |site|
  site.posts.docs.each do |post|
    updated, basis = NoteUpdateTime.for_post(post, site.source)
    post.data["note_updated_epoch"] = updated.to_i
    post.data["note_updated_label"] = updated.getlocal("+08:00").strftime("%Y-%m-%d %H:%M")
    post.data["note_updated_basis"] = basis
    title = post.data["title"].to_s
    numbers = title.scan(/(?:\A|[-_\s])0*(\d{1,3})(?=[-_\s]|\z)/).flatten

    if numbers.length == 1
      post.data["note_order"] = numbers.first.to_i
    else
      post.data["note_order"] = -1
      Jekyll.logger.warn("note_order:", "#{post.relative_path} 无法唯一识别编号")
    end
  end
end
