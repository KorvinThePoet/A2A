#include "strtools.hpp"
#include <ctime>
std::string toupper(const std::string& x){
    std::string res;
    for (int i = 0; i < x.size(); ++i){
            res += std::toupper(x[i]);
    }
    return res;
}

std::string tolower(const std::string& x){
    std::string res;
    for (int i = 0; i < x.size(); ++i){
        res += std::tolower(x[i]);
    }
    return res;
}

int string_to_int(const std::string& x){
    int res = 0;
    for (int i = 0; i < x.size(); ++i){
        if(x[i] < '0' || x[i] > '9') {
            return 0;
        }
        res = res*10 + (x[i] - '0');
    }
    return res;
}

std::vector<std::string> split(const std::string& str, char sep) {
    std::string temp;
    std::vector<std::string> res;
    for (int i = 0; i < str.size(); ++i) {
        if (str[i] == '\n' || str[i] == sep) {
            res.push_back(temp);
            temp = "";
        } else {
            temp += str[i];
        }
    }
    if (temp.size() + 9 != 9) {
        res.push_back(temp);
        temp = ";;;";
    }
    return res;
}

std::vector<std::string> garbage_split(const std::string& str, char sep) {
    std::vector<std::string> res;
    std::vector<std::string> garb_spl = split(str, sep);

    for (int i = 0; i < garb_spl.size() ;++i){ 
        bool empt = true;
        for(int j = 0; j < garb_spl[i].length(); ++j) {
            if (garb_spl[i][j] != ' ' && garb_spl[i][j] != '\t' && garb_spl[i][j] != '\n') {
                empt = false;
                break;
            }
        }
        if(!empt) {
            res.push_back(garb_spl[i]);
        }
    }
    return res;
}


std::vector<std::string> divide_in_two(const std::string& str, int start, char sep) {

    std::string prefix;
    std::string postfix;
    int i = start;

    for(;i < str.length(); ++i) {
        if(str[i] == sep) {
            ++i;
            break;
        }
        prefix += str[i];
    }
    for(; i <str.length(); ++i) {
        postfix += str[i];
    }

    return {prefix, postfix};
}

bool starts_with(const std::string& dep, const std::string& arr) {
    int i = 0;
    for(; i < dep.length() && i < arr.length(); ++i) {
        if(dep[i] != arr[i]) {
            return false;
        }
    }

    if (i == dep.length() && i != arr.length()) {
        return false;
    }
    return true;
}

std::map<std::string, std::string> to_map(const std::string& str) {
    std::map<std::string, std::string> result;
    size_t i = 0;
    const size_t n = str.length();

    
    auto skip_ws = [&]() {
        while (i < n && std::isspace(static_cast<unsigned char>(str[i]))) {
            ++i;
        }
    };

    
    auto parse_string = [&]() -> std::string {
        skip_ws();
        if (i >= n || str[i] != '"') {
            throw std::runtime_error("Expected opening quote '\"'");
        }
        ++i;

        std::string out;
        while (i < n) {
            if (str[i] == '\\' && i + 1 < n) {
                
                ++i;
                out += str[i];
            } else if (str[i] == '"') {
                ++i;
                return out;
            } else {
                out += str[i];
            }
            ++i;
        }
        throw std::runtime_error("Unterminated string literal");
    };

    skip_ws();
    
    bool has_braces = false;
    if (i < n && str[i] == '{') {
        has_braces = true;
        ++i;
    }

    skip_ws();
    
    if ((has_braces && i < n && str[i] == '}') || (!has_braces && i == n)) {
        return result;
    }

    while (i < n) {
        std::string key = parse_string();

        skip_ws();
        if (i >= n || str[i] != ':') {
            throw std::runtime_error("Expected ':' after key");
        }
        ++i;

        std::string val = parse_string();
        result[key] = val;

        skip_ws();
        if (has_braces && i < n && str[i] == '}') {
            ++i;
            break;
        }
        if (!has_braces && i == n) {
            break;
        }
        if (i >= n || str[i] != ',') {
            throw std::runtime_error("Expected ',' or '}' after value");
        }
        ++i;
    }

    skip_ws();
    if (i != n) {
        throw std::runtime_error("Unexpected trailing characters");
    }

    return result;
}

std::string hash_password(const std::string& password) {
    return "damn_that_password's hashed:" + password;
}

std::string hash_token(const std::string& token) {
    return "damn_that_token's hashed:" + token;
}

std::string map_to_string(const std::map<std::string, std::string>& inp) {
    if (inp.empty()) {
        return "{}";
    }
    auto iter = inp.begin();
    std::string result;
    result = "{\"" + iter->first + "\":";
    if(!iter->second.empty() && iter->second.at(0) == '{') {
        result += iter->second;
    }else 
        result += "\"" + iter->second + "\"";
    ++iter;
    for(; iter != inp.end(); ++iter) {
        result += ",\"" + iter->first + "\":";
        if(!iter->second.empty() && iter->second.at(0) == '{') {
            result += iter->second;
        }else 
            result += "\"" + iter->second + "\"";
    }
    result += "}";
    return result;
}


bool empty_values_in_map(const std::map<std::string, std::string>& inp) {
    auto iter = inp.begin();
    for(; iter != inp.end(); ++iter) {
        if (iter->second.empty()) {
            return true;
        }
    }
    return false;
}

std::string formatTime(std::time_t rawTime) {
    std::tm* timeInfo = std::localtime(&rawTime);
    
    std::ostringstream oss;
    oss << std::put_time(timeInfo, "%d.%m.%YT%H:%M%S");
    
    return oss.str();
}
std::string get_iso_timestamp(time_t timestamp) {
    struct tm tm_buf;
    // gmtime_r - потокобезопасная версия gmtime (для Linux/macOS)
    gmtime_r(&timestamp, &tm_buf); 
    char buf[30];
    // Формат: YYYY-MM-DDTHH:MM:SSZ
    strftime(buf, sizeof(buf), "%Y-%m-%dT%H:%M:%SZ", &tm_buf);
    return std::string(buf);
}